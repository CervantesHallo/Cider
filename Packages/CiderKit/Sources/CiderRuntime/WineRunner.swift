import CiderCore
import CiderData
import CiderSchema
import CiderStore
import CryptoKit
import Darwin
import Foundation


public struct LaunchPlan: Codable, Sendable {
    public var bottleID: String
    public var engineID: String
    public var loader: String
    public var argv: [String]
    public var env: [String: String]
    public var cwd: String?
    public var label: String


    public var matchingEnvironmentProfile: EnvironmentProfileTrace? = nil
}

public struct EnvironmentProfileTrace: Codable, Sendable {
    public let id: String
    public let revision: Int
    public let target: String
    public let program: String
    public let contentSHA256: String?
    public let environmentKeys: [String]


    public let differingEnvironmentKeys: [String]
}

public struct SessionHandle: Sendable {
    public let pid: pid_t
    public let directory: URL
    public var log: URL { directory.appendingPathComponent("wine.log") }
    public var warning: String? = nil
}


public enum DebugPreset: String, CaseIterable, Sendable {
    case quiet, `default`, install, verbose

    public var value: String {
        switch self {
        case .quiet: return "-all"
        case .default: return "fixme-all"
        case .install: return "+seh,+tid,+loaddll"
        case .verbose: return "warn+all"
        }
    }
}



public enum SyncMode: String, CaseIterable, Sendable {

    case msync

    case server


    public static let settingKey = "sync"
    public static let `default`: SyncMode = .msync

    public init(setting: String?) { self = setting.flatMap(SyncMode.init(rawValue:)) ?? .default }

    public var environment: [String: String] {
        ["WINEMSYNC": self == .msync ? "1" : "0", "WINEESYNC": "0"]
    }
}



public struct WineRunner: Sendable {
    public let paths: CiderPaths
    public let engine: InstalledEngine
    public let prefix: URL
    public let bottleID: String
    public let locale: BottleLocale
    public let sync: SyncMode

    public let bottleEnvironment: [String: String]


    public let compat: CompatDB?
    private var launchCheck: @Sendable () throws -> Void = {}
    private var mediaPrepared = false
    private var isSwitchingEngine = false

    public func forEngineSwitch() -> WineRunner {
        var copy = self
        copy.isSwitchingEngine = true
        return copy
    }



    public func checkingLaunches(_ check: @escaping @Sendable () throws -> Void) -> WineRunner {
        var copy = self
        let previous = launchCheck
        copy.launchCheck = { try previous(); try check() }
        return copy
    }



    public func preparingMedia(for plan: LaunchPlan,
                               progress: @Sendable (String) -> Void = { _ in }) throws -> WineRunner {
        let previous = launchCheck
        let check: @Sendable () throws -> Void = { try Task.checkCancellation(); try previous() }
        try check()
        guard plan.bottleID == bottleID, plan.engineID == engine.manifest.id,
              plan.loader == engine.wine.path || plan.loader == engine.bin.appendingPathComponent("wine").path else {
            throw CiderError.invalid("启动计划与瓶子引擎不一致。")
        }
        if let block = plan.argv.lazy.compactMap({ Preflight.check(program: $0, db: nil) }).first { throw block }
        let validated = try validatedConfiguration()
        try PatchState.requireRecovered(in: validated.prefix.deletingLastPathComponent())
        if validated.config.settings["cloneSteamBlocked"] == "1" && plan.argv.contains(where: { Preflight.imageName(of: $0) == "steam.exe" }) {
            throw CiderError.invalid("此瓶子是 Steam 前缀的副本，不能在副本中启动 Steam。")
        }


        if let gst = engine.bundledGStreamer {
            let expected = ["GST_PLUGIN_SYSTEM_PATH": gst.appendingPathComponent("lib/gstreamer-1.0").path,
                            "GST_PLUGIN_SCANNER": gst.appendingPathComponent("libexec/gstreamer-1.0/gst-plugin-scanner").path,
                            "GST_REGISTRY": paths.caches.appendingPathComponent("gstreamer/\(engine.manifest.id)/registry.bin").path]
            let actual = environment(debug: .default, extra: plan.env, blocksSteam: validated.config.settings["cloneSteamBlocked"] == "1")
            if expected.contains(where: { actual[$0.key] != $0.value })
                || actual.contains(where: { $0.key.hasPrefix("GST_") && !expected.keys.contains($0.key)
                    && !["GST_DEBUG", "GST_DEBUG_NO_COLOR"].contains($0.key) && !$0.value.isEmpty }) {
                var copy = self; copy.launchCheck = check; copy.mediaPrepared = false; return copy
            }
            if FileSafety.exists(gst.appendingPathComponent("cider-media-runtime.json")),
               FileOperationLock.isHeldByCurrentThread(at: paths.state.appendingPathComponent("locks/bottles/\(bottleID).lock")) {
                throw CiderError.invalid("媒体组件必须在瓶子启动事务之前准备。")
            }
        }
        let outcome = try MediaRuntimePreparation.prepare(engine: engine, paths: paths,
                                                          checking: check, progress: progress)
        try check()
        var copy = self
        copy.launchCheck = check
        copy.mediaPrepared = outcome != .unmanaged
        return copy
    }

    public init(paths: CiderPaths, engine: InstalledEngine, prefix: URL, bottleID: String, locale: BottleLocale,
                sync: SyncMode = .default, bottleEnvironment: [String: String] = [:], compat: CompatDB? = nil) {
        self.paths = paths
        self.engine = engine
        self.prefix = prefix
        self.bottleID = bottleID
        self.locale = locale
        self.sync = sync
        self.bottleEnvironment = bottleEnvironment
        self.compat = compat
    }

    public static let gstreamerFramework = "/Library/Frameworks/GStreamer.framework"

    public func environment(debug: DebugPreset = .default, extra: [String: String] = [:]) -> [String: String] {
        environment(debug: debug, extra: extra, blocksSteam: cloneBlocksSteam)
    }

    private func environment(debug: DebugPreset, extra: [String: String], blocksSteam: Bool) -> [String: String] {
        let host = ProcessInfo.processInfo.environment
        var env: [String: String] = [
            "HOME": host["HOME"] ?? NSHomeDirectory(),
            "USER": host["USER"] ?? NSUserName(),
            "LOGNAME": host["LOGNAME"] ?? NSUserName(),
            "TMPDIR": host["TMPDIR"] ?? NSTemporaryDirectory(),
            "PATH": "\(engine.bin.path):/usr/bin:/bin:/usr/sbin:/sbin",
            "WINEPREFIX": prefix.path,


            "WINELOADER": engine.wine.path,
            "WINEDEBUG": debug.value,

            "WINEDLLOVERRIDES": "winemenubuilder.exe=d",
            "CIDER_BOTTLE": bottleID,
        ]


        env["GST_REGISTRY"] = paths.caches.appendingPathComponent("gstreamer/\(engine.manifest.id)/registry.bin").path
        if let gst = engine.bundledGStreamer {
            env["GST_PLUGIN_SYSTEM_PATH"] = gst.appendingPathComponent("lib/gstreamer-1.0").path
            env["GST_PLUGIN_SCANNER"] = gst.appendingPathComponent("libexec/gstreamer-1.0/gst-plugin-scanner").path
            if FileSafety.exists(gst.appendingPathComponent("cider-media-runtime.json")) {
                env["GST_PLUGIN_PATH"] = ""
            }
        } else if !engine.bundlesGStreamer, FileManager.default.fileExists(atPath: Self.gstreamerFramework) {
            let gst = "\(Self.gstreamerFramework)/Versions/Current"
            env["GST_PLUGIN_SYSTEM_PATH"] = "\(gst)/lib/gstreamer-1.0"
            env["GST_PLUGIN_SCANNER"] = "\(gst)/libexec/gstreamer-1.0/gst-plugin-scanner"
        }
        if let libs = engine.manifest.libraryPaths, !libs.isEmpty {

            env["DYLD_FALLBACK_LIBRARY_PATH"] = (libs.map { engine.directory.appendingPathComponent($0).path } + ["/usr/lib"])
                .joined(separator: ":")
        }
        for (key, value) in bottleEnvironment { env[key] = value }
        for (key, value) in extra {
            let upper = key.uppercased()
            if ["DYLD_", "LD_PRELOAD", "WINELOADER", "WINESERVER", "WINEDLLPATH", "CIDER_"].contains(where: { upper.hasPrefix($0) }) { continue }
            env[key] = value
        }
        env["WINEPREFIX"] = prefix.path
        env["WINELOADER"] = engine.wine.path
        env["CIDER_BOTTLE"] = bottleID

        for (key, value) in sync.environment { env[key] = value }


        var denied = Set(Preflight.gatedExecutables.keys)
        if blocksSteam || isSwitchingEngine { denied.insert("steam.exe") }
        env["CIDER_PREFLIGHT_DENY"] = denied.sorted().joined(separator: ";")
        for (key, value) in locale.environment { env[key] = value }
        return env
    }

    public func plan(program: String, arguments: [String] = [], label: String? = nil, cwd: URL? = nil,
                     debug: DebugPreset = .default, extraEnv: [String: String] = [:]) -> LaunchPlan {


        let profileProgram = program.hasPrefix("/")
            ? WinePathMapping.windowsPath(forHostPath: program, prefix: prefix) : program
        let profileEnv = compat?.profile(exe: profileProgram)?.actions.env ?? [:]
        var effectiveEnvironment = environment(debug: debug, extra: profileEnv.merging(extraEnv) { _, explicit in explicit })
        if engine.manifest.id == EnginePolicy.performancePreviewID, Preflight.imageName(of: program) == "steam.exe" {
            for key in ["DXMT_ALLOW_CROSS_PROCESS_SWAPCHAIN", "WINEMAC_EXPERIMENTAL_REMOTE_RENDERER", "WINEMAC_STEAM_LOGIN_ACTIVE_SPACE"] {
                if effectiveEnvironment[key] == nil { effectiveEnvironment[key] = "1" }
            }
        }
        return LaunchPlan(
            bottleID: bottleID,
            engineID: engine.manifest.id,
            loader: engine.wine.path,
            argv: [program] + arguments,
            env: effectiveEnvironment,
            cwd: cwd?.path,
            label: label ?? URL(fileURLWithPath: program.replacingOccurrences(of: "\\", with: "/")).deletingPathExtension().lastPathComponent,
            matchingEnvironmentProfile: environmentProfileTrace(program: program, effectiveEnvironment: effectiveEnvironment)
        )
    }

    private func environmentProfileTrace(program: String, effectiveEnvironment: [String: String]) -> EnvironmentProfileTrace? {
        let mapped = program.hasPrefix("/")
            ? WinePathMapping.windowsPath(forHostPath: program, prefix: prefix) : program
        guard let profile = compat?.profile(exe: mapped) else { return nil }
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.sortedKeys]
        let digest = (try? encoder.encode(profile)).map { data in
            SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()
        }
        let profileEnvironment = profile.actions.env ?? [:]
        let keys = profileEnvironment.keys.sorted()
        return EnvironmentProfileTrace(id: profile.id, revision: profile.revision, target: profile.target,
                                       program: mapped, contentSHA256: digest, environmentKeys: keys,
                                       differingEnvironmentKeys: keys.filter { effectiveEnvironment[$0] != profileEnvironment[$0] })
    }


    public func launch(_ plan: LaunchPlan) throws -> SessionHandle {
        try launchCheck()
        return try withBottleOperation(checking: launchCheck) {
            try FileOperationLock.withLock(at: EngineStore(paths: paths).operationLock(for: engine.manifest.id), checking: launchCheck) {
                try launchLocked(plan)
            }
        }
    }

    public func withBottleOperation<T>(checking check: () throws -> Void = {}, _ work: () throws -> T) throws -> T {
        _ = try FileSafety.component(bottleID)
        return try FileOperationLock.withLock(at: paths.state.appendingPathComponent("locks/bottles/\(bottleID).lock"), checking: check, work)
    }

    private var cloneBlocksSteam: Bool {
        let url = paths.bottles.appendingPathComponent(bottleID + "/cider-bottle.json")
        guard let config = try? JSONFile.read(BottleConfig.self, from: url) else { return true }
        return config.settings["cloneSteamBlocked"] == "1"
    }

    private func validatedConfiguration() throws -> (config: BottleConfig, prefix: URL) {
        _ = try FileSafety.component(bottleID)
        let configURL = try FileSafety.child(bottleID + "/cider-bottle.json", in: paths.bottles, rejectSymlinks: true)
        let current = try JSONFile.readMetadata(BottleConfig.self, from: configURL)
        let expectedPrefix = try FileSafety.child(bottleID + "/prefix", in: paths.bottles, rejectSymlinks: true)
        guard current.id == bottleID, prefix.isFileURL,
              expectedPrefix.standardizedFileURL.path == prefix.standardizedFileURL.path,
              current.engine.id == engine.manifest.id, current.locale == locale,
              SyncMode(setting: current.settings[SyncMode.settingKey]) == sync else {
            throw CiderError.invalid("瓶子设置已改变，请重新发起启动。")
        }
        return (current, expectedPrefix)
    }

    private func launchLocked(_ plan: LaunchPlan) throws -> SessionHandle {

        if let block = plan.argv.lazy.compactMap({ Preflight.check(program: $0, db: nil) }).first {
            throw block
        }
        let validated = try validatedConfiguration()
        let current = validated.config
        let expectedPrefix = validated.prefix



        if current.settings["cloneSteamBlocked"] == "1" && plan.argv.contains(where: { Preflight.imageName(of: $0) == "steam.exe" }) {
            throw CiderError.invalid("此瓶子是 Steam 前缀的副本，为保护原登录，不能在副本中启动 Steam。请新建瓶子并重新安装登录。")
        }
        try EnginePolicy.requireChildPreflight(engine)
        if mediaPrepared { try MediaRuntimePreparation.requirePrepared(engine: engine, paths: paths) }
        try PatchState.requireRecovered(in: expectedPrefix.deletingLastPathComponent())


        try EngineHost.ensure(engineDirectory: engine.directory, wineRoot: engine.wineRoot,
                              cpuBackend: engine.manifest.cpuBackend)
        var plan = plan

        guard plan.loader == engine.bin.appendingPathComponent("wine").path || plan.loader == engine.wine.path,
              plan.bottleID == bottleID, plan.engineID == engine.manifest.id else { throw CiderError.invalid("启动计划与瓶子引擎不一致。") }
        plan.env = environment(debug: .default, extra: plan.env, blocksSteam: current.settings["cloneSteamBlocked"] == "1")
        if plan.loader == engine.bin.appendingPathComponent("wine").path {
            plan.loader = engine.wine.path
            plan.env["WINELOADER"] = engine.wine.path
        }


        plan.matchingEnvironmentProfile = environmentProfileTrace(program: plan.argv.first ?? "",
                                                                  effectiveEnvironment: plan.env)
        let fm = FileManager.default
        let safeLabel = plan.label.replacingOccurrences(of: "/", with: "_")
        let sessionDir = paths.sessions
            .appendingPathComponent(plan.bottleID, isDirectory: true)
            .appendingPathComponent("\(Identifiers.compactTimestamp())-\(safeLabel)-\(UUID().uuidString)", isDirectory: true)
        try fm.ensureDirectory(sessionDir)
        try JSONFile.write(plan, to: sessionDir.appendingPathComponent("session.json"))


        try fm.ensureDirectory(paths.audit)
        let auditURL = paths.audit.appendingPathComponent("spawn.jsonl")
        let auditFD = open(auditURL.path, O_WRONLY | O_CREAT | O_APPEND | O_CLOEXEC | O_NOFOLLOW, 0o600)
        guard auditFD >= 0 else { throw POSIXError(POSIXErrorCode(rawValue: errno) ?? .EIO) }
        defer { close(auditFD) }
        try launchCheck()
        let pid = try Spawn.launch(
            executable: plan.loader, arguments: plan.argv, environment: plan.env,
            workingDirectory: plan.cwd, logPath: sessionDir.appendingPathComponent("wine.log").path
        )
        var auditWarning: String?
        do {
            try appendAudit(plan: plan, pid: pid, descriptor: auditFD)
        } catch {
            auditWarning = "程序已启动，但审计记录未写入；会话所有权仍保留。"

            try? JSONFile.write(["warning": "spawn audit write failed", "pid": String(pid)],
                                to: sessionDir.appendingPathComponent("audit-warning.json"))
            CiderDiagnostics.warning("Cider: 程序已启动，但审计记录未写入：\(error)")
        }
        return SessionHandle(pid: pid, directory: sessionDir, warning: auditWarning)
    }


    public func runToCompletion(_ plan: LaunchPlan, observation: CommandObservation? = nil,
                                launching launcher: ((LaunchPlan) throws -> SessionHandle)? = nil) throws -> (code: Int32, session: SessionHandle) {
        try Task.checkCancellation()
        try observation?.check()


        let session = try launcher?(plan) ?? launch(plan)

        if Task.isCancelled { try killAll() }
        let code = try Spawn.wait(session.pid, observation: observation)
        try launchCheck()
        try Task.checkCancellation()
        return (code, session)
    }


    public func waitForIdle(observation: CommandObservation? = nil) throws {
        try wineserver(["-w"], observation: observation)
    }



    public func killAll() throws {
        try withBottleOperation { try killAllLocked() }
    }

    private func killAllLocked() throws {
        let matches = { (process: WineProcess) in
            process.bottleID == bottleID && process.prefixPath == prefix.path
        }
        let complete = try Self.drainStop(
            requestStop: { try wineserver(["-k"], allowNoServer: true) },
            scan: { ProcessScanner.scan(includeLoaders: true).filter(matches) },
            terminate: { ProcessScanner.terminate($0, grace: $1, forceWait: $2) },
            unresolved: ProcessScanner.unresolved,
            serverRunning: { BottleActivity.isRunning(prefix: prefix) },
            now: { ProcessInfo.processInfo.systemUptime }, pause: { usleep(100_000) },
            onUnconfirmed: { pending, activeServer in
                let observations = pending.map { process -> String in
                    var info = proc_bsdinfo()
                    errno = 0
                    let read = proc_pidinfo(process.pid, PROC_PIDTBSDINFO, 0, &info, Int32(MemoryLayout<proc_bsdinfo>.size))
                    let code = errno
                    return "pid=\(process.pid),image=\(process.windowsImage),read=\(read),errno=\(code),status=\(info.pbi_status),audit=\(ProcessScanner.refreshedAuditIdentity(process) != nil)"
                }
                try? JSONFile.write(["bottle": bottleID, "serverRunning": String(activeServer),
                                     "unresolved": observations.joined(separator: ";")],
                    to: paths.logs.appendingPathComponent("stop-\(bottleID)-last-failure.json"))
            })
        guard complete else { throw CiderError.invalid("瓶子仍有进程运行，停止未完成：\(bottleID)") }
    }





    static func drainStop(budget: TimeInterval = 12, requestStop: () throws -> Void,
                          scan: () -> [WineProcess],
                          terminate: ([WineProcess], TimeInterval, TimeInterval) -> [WineProcess],
                          unresolved: ([WineProcess]) -> [WineProcess], serverRunning: () -> Bool,
                          now: () -> TimeInterval, pause: () -> Void,
                          onUnconfirmed: ([WineProcess], Bool) -> Void = { _, _ in }) throws -> Bool {
        let deadline = now() + budget
        var pending: [WineProcess] = []
        var first = true
        repeat {
            try requestStop()
            let current = scan()
            pending = unresolved(pending)
            if !current.isEmpty || !pending.isEmpty {
                pending = terminate(Array(Set(pending + current)), first ? 2 : 0.25, first ? 2 : 0.5)
            }
            first = false
            pending = unresolved(pending)
            let empty = pending.isEmpty && scan().isEmpty && !serverRunning()
            pause()
            if empty {



                let late = scan()
                pending = unresolved(pending)
                if pending.isEmpty && late.isEmpty && !serverRunning() { return true }
                pending = Array(Set(pending + late))
            }
        } while now() < deadline
        onUnconfirmed(unresolved(pending), serverRunning())
        return false
    }

    private func wineserver(_ args: [String], allowNoServer: Bool = false, observation: CommandObservation? = nil) throws {
        try observation?.check()
        let log = paths.logs.appendingPathComponent("wineserver.log")
        try FileManager.default.ensureDirectory(paths.logs)
        let pid = try Spawn.launch(executable: engine.wineserver.path, arguments: args,
                                   environment: environment(debug: .quiet), workingDirectory: nil, logPath: log.path)
        let code = try Spawn.wait(pid, observation: observation)
        guard code == 0 || (allowNoServer && code == 1) else {
            throw CiderError.commandFailed(command: "wineserver \(args.joined(separator: " "))", status: code,
                                           output: (try? String(contentsOf: log, encoding: .utf8)) ?? "")
        }
    }

    private func appendAudit(plan: LaunchPlan, pid: pid_t, descriptor: Int32) throws {
        var entry: [String: String] = [
            "t": Identifiers.timestamp(), "pid": String(pid), "bottle": plan.bottleID,
            "engine": plan.engineID, "program": plan.argv.first ?? "",
        ]
        if let profile = plan.matchingEnvironmentProfile {
            entry["profile"] = profile.id
            entry["profile_revision"] = String(profile.revision)
            entry["profile_sha256"] = profile.contentSHA256
            entry["profile_differing_env_keys"] = profile.differingEnvironmentKeys.joined(separator: ";")
        }
        let data = try JSONSerialization.data(withJSONObject: entry, options: [.sortedKeys]) + Data([0x0A])
        try FileOperationLock.withLock(at: paths.state.appendingPathComponent("locks/spawn-audit.lock")) {
            try data.withUnsafeBytes { bytes in
                var offset = 0
                while offset < bytes.count {
                    let count = write(descriptor, bytes.baseAddress!.advanced(by: offset), bytes.count - offset)
                    if count < 0 && errno == EINTR { continue }
                    guard count > 0 else { throw POSIXError(POSIXErrorCode(rawValue: errno) ?? .EIO) }
                    offset += count
                }
            }
        }
    }
}
