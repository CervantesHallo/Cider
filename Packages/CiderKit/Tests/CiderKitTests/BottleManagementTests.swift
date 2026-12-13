import Foundation
import Testing
import CiderRuntime
import CiderStore
@testable import CiderBottle
@testable import CiderCore
@testable import CiderData
@testable import CiderIntegration
@testable import CiderPE
@testable import CiderSchema

private final class ManagementStopRecorder: @unchecked Sendable {
    private let lock = NSLock()
    private var values: [String] = []
    private let failure: Bool
    init(failure: Bool = false) { self.failure = failure }
    func stop(_ store: BottleStore, _ bottle: Bottle) throws {
        lock.lock(); values.append(bottle.config.id); lock.unlock()
        if failure { throw CiderError.invalid("owned stop failure") }
    }
    var calls: [String] { lock.lock(); defer { lock.unlock() }; return values }
}

@Suite struct BottleManagementTests {
    let home = FileManager.default.temporaryDirectory.appendingPathComponent("cider-mgmt-\(UUID().uuidString)")
    var paths: CiderPaths { .standard(environment: ["CIDER_HOME": home.path]) }


    func makeBottle(_ store: BottleStore) throws -> Bottle {
        let config = BottleConfig(id: "test-0001", name: "Test", createdBy: "tests", createdAt: Identifiers.timestamp(),
                                  template: .win10_64, engine: .init(id: "none"), locale: .japanese)
        let bottle = Bottle(config: config, directory: paths.bottles.appendingPathComponent(config.id))
        try FileManager.default.createDirectory(at: bottle.driveC, withIntermediateDirectories: true)
        try "v1".write(to: bottle.driveC.appendingPathComponent("save.dat"), atomically: true, encoding: .utf8)
        try JSONFile.write(config, to: bottle.configURL)
        return bottle
    }

    func read(_ bottle: Bottle) -> String? {
        try? String(contentsOf: bottle.driveC.appendingPathComponent("save.dat"), encoding: .utf8)
    }

    private func installFixture(_ id: String) throws {
        let manifest = EngineManifest(id: id, channel: "experimental", wine: .init(version: "fixture", tree: "fixture"),
                                      root: "engine", requires: .init(macos: "14", rosetta: true),
                                      source: .init(origin: "fixture", sha256: String(repeating: "0", count: 64)),
                                      defaultEligible: false)
        let dir = paths.engines.appendingPathComponent(id)
        try FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
        try JSONFile.write(manifest, to: dir.appendingPathComponent("manifest.json"))
    }

    @Test func reselectUsesLiveSettingsAndInvalidCandidateLeavesPrefixAlone() throws {
        defer { try? FileManager.default.removeItem(at: home) }
        let recorder = ManagementStopRecorder()
        let store = BottleStore(paths: paths, stopOperation: { try recorder.stop($0, $1) })
        let bottle = try makeBottle(store)
        let changed = try store.update(bottle) { $0.name = "Current" }
        let before = try tree(bottle.directory)
        let result = try store.switchEngine(bottle, to: changed.config.engine.id)
        #expect(result.config.name == "Current")
        try installFixture(EnginePolicy.performancePreviewID)
        #expect(throws: CiderError.self) { try store.switchEngine(bottle, to: EnginePolicy.performancePreviewID) }
        #expect(try tree(bottle.directory) == before)
        #expect(recorder.calls.isEmpty)
    }

    @Test func previewSteamFlagsAndUpgradeDenialsAreScoped() throws {
        defer { try? FileManager.default.removeItem(at: home) }
        let store = BottleStore(paths: paths)
        let bottle = try makeBottle(store)
        try installFixture(bottle.config.engine.id)
        try installFixture(EnginePolicy.performancePreviewID)
        let steam = #"C:\Program Files (x86)\Steam\Steam.EXE"#
        let previous = try store.runner(for: bottle).plan(program: steam)
        let preview = try store.update(bottle) { $0.engine = .init(id: EnginePolicy.performancePreviewID) }
        let runner = try store.runner(for: preview)
        let remote = "WINEMAC_EXPERIMENTAL_REMOTE_RENDERER"
        let space = "WINEMAC_STEAM_LOGIN_ACTIVE_SPACE"
        let plan = runner.plan(program: steam, arguments: ["-silent", "-applaunch", "1"])
        #expect(previous.env[remote] == nil)
        #expect(plan.env[remote] == "1" && plan.env[space] == "1")
        #expect(plan.env["DXMT_ALLOW_CROSS_PROCESS_SWAPCHAIN"] == "1")
        #expect(plan.argv == [steam, "-silent", "-applaunch", "1"])
        #expect(runner.plan(program: steam, extraEnv: [remote: "0"]).env[remote] == "0")
        #expect(runner.plan(program: "game.exe").env[space] == nil)
        let maintenance = runner.forEngineSwitch().plan(program: "cmd", extraEnv: ["CIDER_PREFLIGHT_DENY": ""])
        let denied = Set((maintenance.env["CIDER_PREFLIGHT_DENY"] ?? "").split(separator: ";").map(String.init))
        #expect(denied == Set(Preflight.gatedExecutables.keys).union(["steam.exe"]))
        #expect(runner.environment()["CIDER_PREFLIGHT_DENY"] == plan.env["CIDER_PREFLIGHT_DENY"])
        #expect(plan.env["CIDER_PREFLIGHT_DENY"]?.contains("steam.exe") == false)
        let clone = try store.update(preview) { $0.settings["cloneSteamBlocked"] = "1" }
        #expect(try store.runner(for: clone).environment()["CIDER_PREFLIGHT_DENY"] == maintenance.env["CIDER_PREFLIGHT_DENY"])
    }

    private func tree(_ directory: URL) throws -> [String: Data] {
        let base = directory.standardizedFileURL.pathComponents
        let entries = try #require(FileManager.default.enumerator(at: directory, includingPropertiesForKeys: [.isDirectoryKey]))
        var result: [String: Data] = [:]
        for case let file as URL in entries {
            let components = file.standardizedFileURL.pathComponents
            try #require(components.count > base.count && components.starts(with: base))
            let relative = components.dropFirst(base.count).joined(separator: "/")
            if try file.resourceValues(forKeys: [.isDirectoryKey]).isDirectory == true { result[relative + "/"] = Data() }
            else { result[relative] = try Data(contentsOf: file) }
        }
        return result
    }

    @Test func operationAcceptsDirectoryHintsAndRejectsAnotherDirectory() throws {
        defer { try? FileManager.default.removeItem(at: home) }
        let store = BottleStore(paths: paths)
        let bottle = try makeBottle(store)
        for hint in [false, true] {
            let input = Bottle(config: bottle.config, directory: URL(fileURLWithPath: bottle.directory.path, isDirectory: hint))
            #expect(try store.withOperation(input) { $0.config.id } == bottle.config.id)
        }
        let sibling = Bottle(config: bottle.config, directory: bottle.directory.appendingPathExtension("other"))
        #expect(throws: CiderError.self) { try store.withOperation(sibling) { _ in Issue.record("wrong directory accepted") } }
        let remote = Bottle(config: bottle.config, directory: try #require(URL(string: "https://example.invalid" + bottle.directory.path)))
        #expect(throws: CiderError.self) { try store.withOperation(remote) { _ in Issue.record("non-file URL accepted") } }
        let prefix = bottle.prefix
        try FileManager.default.moveItem(at: prefix, to: bottle.directory.appendingPathComponent("saved-prefix"))
        try FileManager.default.createSymbolicLink(at: prefix, withDestinationURL: bottle.directory.appendingPathComponent("saved-prefix"))
        #expect(throws: CiderError.self) { try store.withOperation(bottle) { _ in Issue.record("linked prefix accepted") } }
    }

    @Test func snapshotRestoreRoundTrip() throws {
        defer { try? FileManager.default.removeItem(at: home) }
        let stopped = ManagementStopRecorder()
        let store = BottleStore(paths: paths, stopOperation: stopped.stop)
        let bottle = try makeBottle(store)
        try store.snapshot(bottle, reason: "first")
        #expect(store.snapshots(of: bottle).map(\.reason) == ["first"])

        try "v2".write(to: bottle.driveC.appendingPathComponent("save.dat"), atomically: true, encoding: .utf8)
        try store.rename(bottle, to: "Renamed")
        let current = try store.bottle("test-0001")
        let restored = try store.restore(current, to: try #require(store.snapshots(of: bottle).last))
        #expect(read(restored) == "v1")
        #expect(restored.config.name == "Renamed")
        #expect(store.snapshots(of: bottle).count == 2)
        #expect(stopped.calls == [bottle.config.id, bottle.config.id])
    }

    @Test func duplicateClonesThePrefix() throws {
        defer { try? FileManager.default.removeItem(at: home) }
        let stopped = ManagementStopRecorder()
        let store = BottleStore(paths: paths, stopOperation: stopped.stop)
        let bottle = try makeBottle(store)
        let copy = try store.duplicate(bottle, name: "Copy of Test")
        #expect(copy.config.id != bottle.config.id)
        #expect(read(copy) == "v1")
        #expect(try store.list().count == 2)
        #expect(stopped.calls == [bottle.config.id])
    }

    @Test(arguments: ["snapshot", "duplicate", "export", "delete", "restore"])
    func stopFailurePreservesManagedFiles(operation: String) throws {
        defer { try? FileManager.default.removeItem(at: home) }
        let setupStop = ManagementStopRecorder()
        let setup = BottleStore(paths: paths, stopOperation: setupStop.stop)
        let bottle = try makeBottle(setup)
        try setup.snapshot(bottle, reason: "source")
        let snapshot = try #require(setup.snapshots(of: bottle).first)
        try "v2".write(to: bottle.driveC.appendingPathComponent("save.dat"), atomically: true, encoding: .utf8)
        let before = try tree(paths.bottles)
        let output = home.appendingPathComponent("out")
        try FileManager.default.createDirectory(at: output, withIntermediateDirectories: true)
        try Data("existing".utf8).write(to: output.appendingPathComponent("Test.ciderbottle"))
        let outputBefore = try tree(output)
        let stopped = ManagementStopRecorder(failure: true)
        let store = BottleStore(paths: paths, stopOperation: stopped.stop)
        #expect(throws: CiderError.self) {
            switch operation {
            case "snapshot": _ = try store.snapshot(bottle, reason: "rejected")
            case "duplicate": _ = try store.duplicate(bottle, name: "Rejected")
            case "export": _ = try store.exportArchive(bottle, to: output)
            case "delete": try store.delete(bottle)
            case "restore": _ = try store.restore(bottle, to: snapshot)
            default: Issue.record("unknown operation")
            }
        }
        #expect(stopped.calls == [bottle.config.id])
        #expect(try tree(paths.bottles) == before)
        #expect(try tree(output) == outputBefore)
    }

    @Test func publicInitializerRequiresTheRealEngineToStop() throws {
        defer { try? FileManager.default.removeItem(at: home) }
        let store = BottleStore(paths: paths)
        let bottle = try makeBottle(store)
        let before = try tree(paths.bottles)
        do {
            _ = try store.snapshot(bottle, reason: "must stop")
            Issue.record("missing engine accepted")
        } catch CiderError.notFound(let message) {
            #expect(message == "engine none")
        }
        #expect(try tree(paths.bottles) == before)
    }

    @Test func launchersShowUpInTheLibrary() throws {
        defer { try? FileManager.default.removeItem(at: home) }
        let store = BottleStore(paths: paths)
        let bottle = try store.saveLauncher(.init(id: "l1", name: "Tool", program: #"C:\tool.exe"#, arguments: ["-x"]),
                                            in: try makeBottle(store))
        let apps = AppCatalog(iconCache: IconCache(directory: home.appendingPathComponent("icons"))).apps(in: bottle)
        let app = try #require(apps.first { $0.title == "Tool" })
        #expect(app.launchProgram == #"C:\tool.exe"#)
        #expect(app.launchArguments == ["-x"])
        #expect(try store.removeLauncher(id: "l1", from: bottle).config.launchers == [])
    }

    @Test func builtinLauncherShowsUpToo() throws {
        defer { try? FileManager.default.removeItem(at: home) }
        let store = BottleStore(paths: paths)
        let bottle = try store.saveLauncher(.init(id: "n", name: "记事本", program: "notepad"), in: try makeBottle(store))
        let reloaded = try store.bottle(bottle.config.id)
        let apps = AppCatalog(iconCache: IconCache(directory: home.appendingPathComponent("icons"))).apps(in: reloaded)
        #expect(apps.contains { $0.title == "记事本" })
    }

    @Test func hostPathLauncherUsesWineDriveForOwnership() throws {
        defer { try? FileManager.default.removeItem(at: home) }
        let store = BottleStore(paths: paths)
        let base = try makeBottle(store)
        let host = base.driveC.appendingPathComponent("Tools/a.exe").path
        let bottle = try store.saveLauncher(.init(id: "host", name: "Host", program: host, arguments: []), in: base)
        let app = try #require(AppCatalog(iconCache: IconCache(directory: home.appendingPathComponent("icons"))).apps(in: bottle).first { $0.title == "Host" })
        #expect(app.launchProgram == host)
        #expect(app.owns(WineProcess(pid: 1, bottleID: bottle.config.id, windowsImage: #"C:\Tools\a.exe"#)))
        #expect(WindowsPath.windowsPath(forHostPath: "/opt/Tools/a.exe", in: bottle) == #"Z:\opt\Tools\a.exe"#)
    }
}

extension BottleManagementTests {
    @Test func archiveRoundTripPreservesNameWithNewIdentity() throws {
        defer { try? FileManager.default.removeItem(at: home) }
        let stopped = ManagementStopRecorder()
        let store = BottleStore(paths: paths, stopOperation: stopped.stop)
        let bottle = try makeBottle(store)
        try store.snapshot(bottle, reason: "stays behind")
        let archive = try store.exportArchive(bottle, to: home.appendingPathComponent("out"))
        #expect(archive.pathExtension == "ciderbottle")
        let imported = try store.importArchive(archive)
        #expect(imported.config.id != bottle.config.id)
        #expect(imported.config.name == bottle.config.name)
        #expect(read(imported) == "v1")
        #expect(read(bottle) == "v1")
        #expect(try store.list().count == 2)
        #expect(store.snapshots(of: imported).isEmpty)
        #expect(stopped.calls == [bottle.config.id, bottle.config.id])
    }

    @Test func findsCrossOverAndWhiskyBottlesAndRefuses32Bit() throws {
        defer { try? FileManager.default.removeItem(at: home) }
        let fm = FileManager.default
        let fakeHome = home.appendingPathComponent("home")
        let cx = fakeHome.appendingPathComponent("Library/Application Support/CrossOver/Bottles/Galgame")
        let wk = fakeHome.appendingPathComponent("Library/Containers/com.isaacmarovitz.Whisky/Bottles/1234")
        for (dir, arch) in [(cx, "win32"), (wk, "win64")] {
            try fm.createDirectory(at: dir.appendingPathComponent("drive_c"), withIntermediateDirectories: true)
            try "WINE REGISTRY Version 2\n#arch=\(arch)\n".write(to: dir.appendingPathComponent("system.reg"), atomically: true, encoding: .utf8)
        }
        try (["name": "Whisky Games"] as NSDictionary).write(to: wk.appendingPathComponent("Metadata.plist"))
        let store = BottleStore(paths: paths)
        let found = store.foreignBottles(home: fakeHome)
        #expect(Set(found.map(\.name)) == ["Galgame", "Whisky Games"])
        let cx32 = try #require(found.first { $0.source == .crossover })
        #expect(throws: CiderError.self) { try store.importForeign(cx32, locale: .japanese) }
    }
}

@Suite struct DiagnosticsTests {
    @Test func redactsHomeAndAccountName() {
        let text = #"/Users/alice/Library/x C:\users\alice\AppData Z:\Users\alice alice-mbp"#
        let out = String(decoding: Diagnostics.redact(Data(text.utf8), home: "/Users/alice", user: "alice"), as: UTF8.self)
        #expect(!out.contains("alice"))
        #expect(out.contains("~/Library/x"))
        #expect(out.contains(#"C:\users\<user>\AppData"#))
    }

    @Test func truncatesHugeLogsKeepingBothEnds() {
        let data = Data(repeating: 65, count: 100) + Data(repeating: 66, count: 100)
        let out = Diagnostics.truncated(data, limit: 40)
        #expect(out.first == 65 && out.last == 66)
        #expect(out.count < data.count)
    }
}

extension BottleManagementTests {
    @Test func readsDWORDsFromWineRegistryFiles() throws {
        defer { try? FileManager.default.removeItem(at: home) }
        let store = BottleStore(paths: paths)
        let bottle = try makeBottle(store)
        let reg = """
        WINE REGISTRY Version 2

        [Software\\\\Microsoft\\\\VisualStudio\\\\14.0\\\\VC\\\\Runtimes\\\\x64] 1790517694
        #time=1dd4e88b4d64f74
        "Bld"=dword:00008681
        "Installed"=dword:00000001

        [Software\\\\Other] 1
        "Bld"=dword:0000ffff
        """
        try reg.write(to: bottle.prefix.appendingPathComponent("system.reg"), atomically: true, encoding: .utf8)
        let installer = RecipeInstaller(store: store, db: CompatDB())
        #expect(installer.registryDWORD(#"HKLM\Software\Microsoft\VisualStudio\14.0\VC\Runtimes\x64"#, "Bld", in: bottle) == 0x8681)
        #expect(installer.registryDWORD(#"HKLM\Software\Microsoft\VisualStudio\14.0\VC\Runtimes\x64"#, "Missing", in: bottle) == nil)
        #expect(installer.registryKeyExists(#"HKLM\Software\Other"#, in: bottle))
    }
}

extension BottleManagementTests {
    @Test func supportBundleKeepsRealSessionsAndAttachedExitRecords() throws {
        defer { try? FileManager.default.removeItem(at: home) }
        let store = BottleStore(paths: paths)
        let bottle = try makeBottle(store)
        let root = paths.sessions.appendingPathComponent(bottle.config.id)
        for index in 0..<3 {
            let session = root.appendingPathComponent("20261017T00000\(index)-owned")
            try FileManager.default.createDirectory(at: session, withIntermediateDirectories: true)
            try Data("owned-real-\(index)\n".utf8).write(to: session.appendingPathComponent("wine.log"))
            try Data("{\"owned\":\(index)}".utf8).write(to: session.appendingPathComponent("session.json"))
            try Data("{\"request\":true}".utf8).write(to: session.appendingPathComponent("exit-capture-request.json"))
            try Data("{\"windows_exit_code\":256}".utf8).write(to: session.appendingPathComponent("exit-capture-result.json"))
        }
        for index in 0..<6 {
            let scratch = root.appendingPathComponent("capture-legacy-\(index)")
            try FileManager.default.createDirectory(at: scratch, withIntermediateDirectories: true)
            try Data("{\"legacy\":true}".utf8).write(to: scratch.appendingPathComponent("request.json"))
        }
        let archive = try Diagnostics.bundle(for: bottle, store: store, recentSessions: 2, to: home.appendingPathComponent("support"))
        let entries = try Command.run("/usr/bin/unzip", ["-Z1", archive.path]).split(separator: "\n").map(String.init)
        let logs = entries.filter { $0.hasSuffix("/wine.log") }
        let results = entries.filter { $0.hasSuffix("/exit-capture-result.json") }
        #expect(logs.count == 2 && results.count == 2)
        let latest = try #require(logs.first { $0.contains("session-1/") })
        #expect(try Command.run("/usr/bin/unzip", ["-p", archive.path, latest]).contains("owned-real-2"))
        for name in logs { #expect(try Command.run("/usr/bin/unzip", ["-p", archive.path, name]).contains("owned-real-")) }
        for name in results { #expect(try Command.run("/usr/bin/unzip", ["-p", archive.path, name]).contains("256")) }
    }

    @Test func readsPerProgramWindowsVersion() throws {
        defer { try? FileManager.default.removeItem(at: home) }
        let store = BottleStore(paths: paths)
        let bottle = try makeBottle(store)
        try """
        WINE REGISTRY Version 2

        [Software\\\\Wine\\\\AppDefaults\\\\SenrenBanka.exe] 1790517694
        #time=1dd4e88b4d64f74
        "Version"="win7"
        """.write(to: bottle.prefix.appendingPathComponent("user.reg"), atomically: true, encoding: .utf8)
        #expect(store.registryString(#"HKCU\Software\Wine\AppDefaults\SenrenBanka.exe"#, "Version", in: bottle) == "win7")
        #expect(store.registryString(#"HKCU\Software\Wine\AppDefaults\Other.exe"#, "Version", in: bottle) == nil)
    }
}

extension BottleManagementTests {
    @Test func bottleSwitchesBecomeEnvironment() {
        #expect(BottleStore.environment(for: ["metalHUD": "1"]) == ["MTL_HUD_ENABLED": "1"])
        #expect(BottleStore.environment(for: [:]).isEmpty)
        #expect(BottleStore.environment(for: ["advertiseAVX": "1"])["ROSETTA_ADVERTISE_AVX"] == "1")
    }
}
