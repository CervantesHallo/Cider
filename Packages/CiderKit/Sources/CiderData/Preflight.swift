import Foundation




public enum Preflight {


    public static let gatedExecutables: [String: String] = [
        "yuanshen.exe": "cider:com.mihoyo.ys",
        "genshinimpact.exe": "cider:com.mihoyo.ys",
        "starrail.exe": "cider:com.mihoyo.sr",
        "zenlesszonezero.exe": "cider:com.mihoyo.zzz",
    ]


    public struct Block: Error, Sendable, Equatable, CustomStringConvertible {
        public var gameID: String
        public var image: String
        public var title: String
        public var reason: String
        public var routes: [GameEntry.Route]
        public var description: String { "\(title)：\(reason)" }
    }


    public static func imageName(of program: String) -> String {
        let normalized = program.replacingOccurrences(of: "\\", with: "/")
        return (normalized.split(separator: "/").last.map(String.init) ?? normalized).lowercased()
    }



    public static func check(program: String, db: CompatDB?, key: (String) -> VerdictKey? = { _ in nil }) -> Block? {
        let image = imageName(of: program)
        guard let gameID = gatedExecutables[image] else { return nil }
        if let db, let k = key(gameID), [.playable, .playableCaveats].contains(db.verdict(for: k).result) { return nil }
        let game = db?.games[gameID]
        return Block(
            gameID: gameID, image: image,
            title: game?.name(for: ["zh-Hans"]) ?? image,
            reason: "Cider 尚未完成这款游戏所需的 Windows 内核兼容验证，目前主动拦截本地启动。下载完成不会解除这个限制；安装状态与本地运行支持分别判断。",
            routes: game?.routes ?? [])
    }
}

extension GameEntry {

    public struct Route: Codable, Sendable, Equatable {
        public enum Form: String, Codable, Sendable { case web, windowsCloudClient = "windows-cloud-client", nativeMacOS = "native-macos" }
        public var kind: String
        public var form: Form
        public var name: [String: String]
        public var url: String
    }
}
