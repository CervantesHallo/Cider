import AppKit
import CiderBottle
import CiderIntegration
import CiderRuntime
import CiderStore
import Darwin

struct SteamWindowActivation: Sendable {
    let processes: [WineProcess]
    let loaderPaths: Set<String>

    static func find(for item: CatalogApp, in bottle: Bottle, engine: InstalledEngine) -> Self? {
        guard item.kind == .steamClient, item.bottleID == bottle.config.id else { return nil }
        let launchImage = item.launchProgram.replacingOccurrences(of: "\\", with: "/").lowercased()
        guard launchImage.hasSuffix("/steam.exe") else { return nil }
        let helperImage = launchImage.dropLast("steam.exe".count).appending("bin/cef/cef.win64/steamwebhelper.exe")
        let loader = engine.wine.standardizedFileURL.path
        var paths: Set<String> = [loader]
        let architectures = ["rosetta-x86_64": "x86_64", "fex-arm64": "aarch64"]
        if let arch = architectures[engine.manifest.cpuBackend] {
            let native = engine.wineRoot.appendingPathComponent("lib/wine/\(arch)-unix/wine").standardizedFileURL.path
            var loaderInfo = stat(), nativeInfo = stat()
            if lstat(loader, &loaderInfo) == 0, lstat(native, &nativeInfo) == 0,
               loaderInfo.st_mode & S_IFMT == S_IFREG, nativeInfo.st_mode & S_IFMT == S_IFREG,
               loaderInfo.st_dev == nativeInfo.st_dev, loaderInfo.st_ino == nativeInfo.st_ino {
                paths.insert(native)
            }
        }
        let processes = ProcessScanner.scan(prefixes: [bottle.config.id: bottle.prefix])
            .filter { $0.normalizedImage == helperImage }
        return Self(processes: processes, loaderPaths: paths)
    }

    @MainActor func request() -> Bool {
        guard NSApp.isActive else { return false }
        let candidates = processes.compactMap { process -> (WineProcess, NSRunningApplication)? in
            guard let app = NSRunningApplication(processIdentifier: process.pid),
                  !app.isTerminated, app.activationPolicy == .regular,
                  let path = app.executableURL?.standardizedFileURL.path,
                  loaderPaths.contains(path) else { return nil }
            return (process, app)
        }
        guard candidates.count == 1, let (process, target) = candidates.first,
              let birth = process.startTime else { return false }
        var info = proc_bsdinfo()
        guard proc_pidinfo(process.pid, PROC_PIDTBSDINFO, 0, &info, Int32(MemoryLayout<proc_bsdinfo>.size))
                == MemoryLayout<proc_bsdinfo>.size,
              info.pbi_uid == getuid(), info.pbi_status != SZOMB,
              info.pbi_start_tvsec * 1_000_000 + info.pbi_start_tvusec == birth,
              !target.isTerminated, NSApp.isActive else { return false }
        NSApp.yieldActivation(to: target)
        return target.activate(from: NSRunningApplication.current, options: [])
    }
}
