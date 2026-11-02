import CiderBottle
import CiderCore
import Foundation


public struct SteamGame: Equatable, Sendable {
    public let appID: String
    public let name: String
    public let installDir: String

    public let directory: URL
    public let sizeOnDisk: Int64
    public let stateFlags: Int
    public let lastPlayed: Date?
    public var bytesToDownload: Int64 = 0
    public var bytesDownloaded: Int64 = 0

    public var artworkDirectory: URL?


    public var isInstalled: Bool { stateFlags & 4 != 0 && stateFlags & 2 == 0 && stateFlags & 1024 == 0 }


    public var downloadProgress: Double? {
        guard !isInstalled, bytesToDownload > 0 else { return nil }
        return min(1, Double(bytesDownloaded) / Double(bytesToDownload))
    }


    public var headerImageURL: URL { local("header.jpg") ?? cdn("header.jpg") }
    public var capsuleImageURL: URL { local("library_600x900.jpg") ?? cdn("library_600x900.jpg") }
    public var heroImageURL: URL { local("library_hero.jpg") ?? cdn("library_hero.jpg") }
    public var logoImageURL: URL? { local("logo.png") }

    public var iconImageURL: URL? {
        guard let dir = artworkDirectory,
              let files = try? FileManager.default.contentsOfDirectory(atPath: dir.path) else { return nil }
        let known: Set<String> = ["header.jpg", "library_600x900.jpg", "library_hero.jpg", "library_hero_blur.jpg", "logo.png"]
        return files.first { $0.hasSuffix(".jpg") && !known.contains($0) && $0.count >= 40 }.map { dir.appendingPathComponent($0) }
    }



    func local(_ file: String) -> URL? {
        guard let dir = artworkDirectory else { return nil }
        let fm = FileManager.default
        let stem = (file as NSString).deletingPathExtension, ext = (file as NSString).pathExtension
        for lang in ["", "schinese", "tchinese", "japanese", "koreana", "english"] {
            let url = dir.appendingPathComponent(lang.isEmpty ? file : "\(stem)_\(lang).\(ext)")
            if fm.fileExists(atPath: url.path) { return url }
        }
        return nil
    }


    func cdn(_ file: String) -> URL { URL(string: "https://cdn.akamai.steamstatic.com/steam/apps/\(appID)/\(file)")! }
}


public struct SteamLibrary: Sendable {
    public let bottle: Bottle

    public init(bottle: Bottle) { self.bottle = bottle }






    public static let uiEnvironment: [String: String] = [
        "DXMT_ALLOW_CROSS_PROCESS_SWAPCHAIN": "1",
    ]
    public static let uiArguments: [String] = []


    public static func gameArguments(appID: String) -> [String] { uiArguments + ["-silent", "-applaunch", appID] }


    public static let steamWindowsPaths = [#"C:\Program Files (x86)\Steam"#, #"C:\Program Files\Steam"#]


    public var steamDirectory: URL? {
        Self.steamWindowsPaths.lazy
            .compactMap { try? WindowsPath.hostURL(for: $0, in: bottle) }
            .first { FileManager.default.fileExists(atPath: $0.appendingPathComponent("steam.exe").path) }
    }


    public var steamExecutableWindowsPath: String? {
        Self.steamWindowsPaths.first { path in
            (try? WindowsPath.hostURL(for: path, in: bottle))
                .map { FileManager.default.fileExists(atPath: $0.appendingPathComponent("steam.exe").path) } ?? false
        }.map { $0 + #"\steam.exe"# }
    }


    public func libraryFolders() throws -> [URL] {
        guard let steam = steamDirectory else { return [] }
        var folders = [steam]
        let vdfURL = steam.appendingPathComponent("steamapps/libraryfolders.vdf")
        if let text = try? String(contentsOf: vdfURL, encoding: .utf8) {
            let root = try VDF.parse(text)
            let list = root["libraryfolders"] ?? root["LibraryFolders"]
            for entry in list?.entries ?? [] {

                let windowsPath = entry.value["path"]?.string ?? entry.value.string
                guard let windowsPath, windowsPath.contains(":") else { continue }
                if let url = try? WindowsPath.hostURL(for: windowsPath, in: bottle),
                   !folders.contains(where: { $0.standardizedFileURL == url.standardizedFileURL }) {
                    folders.append(url)
                }
            }
        }
        return folders
    }

    public func games() throws -> [SteamGame] {
        var games: [SteamGame] = []
        for folder in try libraryFolders() {
            let steamapps = folder.appendingPathComponent("steamapps", isDirectory: true)
            guard let files = try? FileManager.default.contentsOfDirectory(atPath: steamapps.path) else { continue }
            for file in files where file.hasPrefix("appmanifest_") && file.hasSuffix(".acf") {
                guard let text = try? String(contentsOf: steamapps.appendingPathComponent(file), encoding: .utf8),
                      let state = try? VDF.parse(text)["AppState"],
                      let appID = state["appid"]?.string, let name = state["name"]?.string else { continue }
                let installDir = state["installdir"]?.string ?? name
                let lastPlayed = state["LastPlayed"]?.string.flatMap(TimeInterval.init).flatMap { $0 > 0 ? Date(timeIntervalSince1970: $0) : nil }
                var game = SteamGame(
                    appID: appID, name: name, installDir: installDir,
                    directory: steamapps.appendingPathComponent("common/\(installDir)", isDirectory: true),
                    sizeOnDisk: Int64(state["SizeOnDisk"]?.string ?? "") ?? 0,
                    stateFlags: Int(state["StateFlags"]?.string ?? "") ?? 0,
                    lastPlayed: lastPlayed
                )
                game.bytesToDownload = Int64(state["BytesToDownload"]?.string ?? "") ?? 0
                game.bytesDownloaded = Int64(state["BytesDownloaded"]?.string ?? "") ?? 0
                if let steam = steamDirectory {
                    let art = steam.appendingPathComponent("appcache/librarycache/\(appID)", isDirectory: true)
                    if FileManager.default.fileExists(atPath: art.path) { game.artworkDirectory = art }
                }
                games.append(game)
            }
        }

        let tools: Set<String> = ["228980"]
        return games.filter { !tools.contains($0.appID) }
            .sorted { ($0.lastPlayed ?? .distantPast, $1.name) > ($1.lastPlayed ?? .distantPast, $0.name) }
    }
}


public enum WindowsPath {

    public static func windowsPath(forHostPath path: String, in bottle: Bottle) -> String {
        WinePathMapping.windowsPath(forHostPath: path, prefix: bottle.prefix)
    }

    public static func hostURL(for windowsPath: String, in bottle: Bottle) throws -> URL {
        let normalized = windowsPath.replacingOccurrences(of: "/", with: "\\")
        let head = Array(normalized.unicodeScalars.prefix(3))
        guard !normalized.contains("\0"), head.count == 3,
              (65...90).contains(head[0].value) || (97...122).contains(head[0].value),
              head[1].value == 58, head[2].value == 92 else {
            throw CiderError.invalid("需要绝对 Windows 盘符路径：\(windowsPath)")
        }
        let drive = normalized.prefix(1).lowercased()


        var rest: [String] = []
        for part in normalized.dropFirst(3).split(separator: "\\") {
            if part == "." { continue }
            if part == ".." { if !rest.isEmpty { rest.removeLast() }; continue }
            rest.append(String(part))
        }
        let driveLink = bottle.prefix.appendingPathComponent("dosdevices/\(drive):")
        let base = drive == "c" ? bottle.driveC : driveLink.resolvingSymlinksInPath()
        return rest.reduce(base) { $0.appendingPathComponent($1) }
    }



    public static func workingDirectory(_ path: String?, in bottle: Bottle) throws -> URL? {
        guard let path, !path.isEmpty else { return nil }
        guard !path.contains("\0") else { throw CiderError.invalid("工作目录路径无效。") }
        let directory = path.hasPrefix("/") ? URL(fileURLWithPath: path, isDirectory: true)
            : try hostURL(for: path, in: bottle)
        var isDirectory: ObjCBool = false
        guard FileManager.default.fileExists(atPath: directory.path, isDirectory: &isDirectory), isDirectory.boolValue else {
            throw CiderError.invalid("工作目录不存在或不是文件夹：\(path)")
        }
        return directory
    }
}
