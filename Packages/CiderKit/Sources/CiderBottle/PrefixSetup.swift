import CiderCore
import CiderRuntime
import CiderSchema
import Foundation


public enum RegValue: Equatable, Sendable {
    case string(String)
    case multiString([String])
    case dword(UInt32)

    case delete
}



public enum PrefixSetup {

    public static let revision = 2
    public static let revisionKey = "prefixRevision"




    public static let fontReplacements: [(key: String, values: [(String, String)])] = [
        (#"HKEY_CURRENT_USER\Software\Wine\Fonts\Replacements"#, [

            ("MS Gothic", "Hiragino Sans"), ("MS PGothic", "Hiragino Sans"), ("MS UI Gothic", "Hiragino Sans"),
            ("ＭＳ ゴシック", "Hiragino Sans"), ("ＭＳ Ｐゴシック", "Hiragino Sans"),
            ("MS Mincho", "Hiragino Mincho ProN"), ("MS PMincho", "Hiragino Mincho ProN"),
            ("ＭＳ 明朝", "Hiragino Mincho ProN"), ("ＭＳ Ｐ明朝", "Hiragino Mincho ProN"),
            ("Meiryo", "Hiragino Sans"), ("メイリオ", "Hiragino Sans"), ("Meiryo UI", "Hiragino Sans"),
            ("Yu Gothic", "Hiragino Sans"), ("游ゴシック", "Hiragino Sans"),
            ("Yu Mincho", "Hiragino Mincho ProN"), ("游明朝", "Hiragino Mincho ProN"),

            ("SimSun", "Songti SC"), ("宋体", "Songti SC"), ("NSimSun", "Songti SC"), ("新宋体", "Songti SC"),
            ("SimHei", "PingFang SC"), ("黑体", "PingFang SC"),
            ("Microsoft YaHei", "PingFang SC"), ("微软雅黑", "PingFang SC"), ("Microsoft YaHei UI", "PingFang SC"),
            ("DengXian", "PingFang SC"), ("等线", "PingFang SC"),

            ("MingLiU", "PingFang TC"), ("細明體", "PingFang TC"), ("PMingLiU", "PingFang TC"), ("新細明體", "PingFang TC"),
            ("Microsoft JhengHei", "PingFang TC"), ("微軟正黑體", "PingFang TC"), ("Microsoft JhengHei UI", "PingFang TC"),

            ("Gulim", "Apple SD Gothic Neo"), ("굴림", "Apple SD Gothic Neo"),
            ("Malgun Gothic", "Apple SD Gothic Neo"), ("맑은 고딕", "Apple SD Gothic Neo"),
        ]),
    ]






    public static func uiFonts(for locale: BottleLocale) -> [(key: String, values: [(String, RegValue)])] {
        let sc = "Hiragino Sans GB.ttc,Hiragino Sans GB"
        let tc = "STHeiti Medium.ttc,Heiti TC"
        let jp = "ヒラギノ角ゴシック W3.ttc,Hiragino Sans"
        let kr = "AppleSDGothicNeo.ttc,Apple SD Gothic Neo"
        let (dialog, fallbacks): (String?, [String]) = switch locale.ui {
        case "zh-Hans": ("Microsoft YaHei UI", [sc, jp, tc, kr])
        case "zh-Hant": ("Microsoft JhengHei UI", [tc, sc, jp, kr])
        case "ja": ("MS UI Gothic", [jp, sc, tc, kr])
        case "ko": ("Malgun Gothic", [kr, jp, sc, tc])
        default: (nil, [jp, sc, tc, kr])
        }
        let latinFaces = ["Tahoma", "Segoe UI", "Microsoft Sans Serif", "MS Sans Serif", "Arial", "Verdana",
                          "Lucida Sans Unicode", "Trebuchet MS", "Times New Roman", "Courier New"]
        var entries: [(key: String, values: [(String, RegValue)])] = [
            (#"HKEY_LOCAL_MACHINE\Software\Microsoft\Windows NT\CurrentVersion\FontLink\SystemLink"#,
             latinFaces.map { ($0, .multiString(fallbacks)) }),
        ]
        if let dialog {
            entries.append((#"HKEY_LOCAL_MACHINE\Software\Microsoft\Windows NT\CurrentVersion\FontSubstitutes"#,
                            [("MS Shell Dlg", .string(dialog)), ("MS Shell Dlg 2", .string(dialog))]))
        }
        return entries
    }



    public static func highResolution(_ on: Bool) -> [(key: String, values: [(String, RegValue)])] {
        let dpi: UInt32 = on ? 192 : 96
        return [
            (#"HKEY_CURRENT_USER\Software\Wine\Mac Driver"#, [("RetinaMode", .string(on ? "y" : "n"))]),
            (#"HKEY_CURRENT_USER\Control Panel\Desktop"#, [("LogPixels", .dword(dpi))]),
            (#"HKEY_LOCAL_MACHINE\System\CurrentControlSet\Hardware Profiles\Current\Software\Fonts"#, [("LogPixels", .dword(dpi))]),
        ]
    }


    public static func upgrade(bottle: Bottle, runner: WineRunner, from: Int) throws {
        if from < 2 {
            try importRegistry(fontReplacements, named: "fonts", bottle: bottle, runner: runner)
            try importRegistry(uiFonts(for: bottle.config.locale), named: "ui-fonts", bottle: bottle, runner: runner)
        }
    }




    public static func isolateShellFolders(in driveC: URL) throws {
        let fm = FileManager.default
        let users = try FileSafety.child("users", in: driveC, rejectSymlinks: true)
        guard let profiles = try? fm.contentsOfDirectory(at: users, includingPropertiesForKeys: nil) else { return }
        for profile in profiles {
            _ = try FileSafety.child("users/" + profile.lastPathComponent, in: driveC, rejectSymlinks: true)
            guard let items = try? fm.contentsOfDirectory(at: profile, includingPropertiesForKeys: [.isSymbolicLinkKey]) else { continue }
            for item in items where (try? item.resourceValues(forKeys: [.isSymbolicLinkKey]).isSymbolicLink) == true {
                try fm.removeItem(at: item)
                try fm.createDirectory(at: item, withIntermediateDirectories: false)
            }
        }
    }

    public static func importRegistry(_ entries: [(key: String, values: [(String, String)])], named name: String,
                                      bottle: Bottle, runner: WineRunner) throws {
        try importRegistry(entries.map { ($0.key, $0.values.map { ($0.0, RegValue.string($0.1)) }) }, named: name,
                           bottle: bottle, runner: runner)
    }


    public static func importRegistry(_ entries: [(key: String, values: [(String, RegValue)])], named name: String,
                                      bottle: Bottle, runner: WineRunner) throws {
        let dir = bottle.driveC.appendingPathComponent("cider", isDirectory: true)
        try FileManager.default.ensureDirectory(dir)
        let file = dir.appendingPathComponent("\(name).reg")
        try regFile(entries).write(to: file)
        let result = try runner.runToCompletion(runner.plan(program: "regedit", arguments: ["/S", #"C:\cider\\#(name).reg"#], label: "regedit-\(name)"))
        guard result.code == 0 else {
            throw CiderError.commandFailed(command: "regedit /S \(name).reg", status: result.code, output: "")
        }
    }

    static func regFile(_ entries: [(key: String, values: [(String, RegValue)])]) -> Data {
        func quote(_ s: String) -> String {
            "\"" + s.replacingOccurrences(of: "\\", with: "\\\\").replacingOccurrences(of: "\"", with: "\\\"") + "\""
        }
        func encode(_ value: RegValue) -> String {
            switch value {
            case .string(let s): return quote(s)
            case .multiString(let list):

                var bytes: [UInt8] = []
                for s in list { bytes += Array(s.data(using: .utf16LittleEndian)!) + [0, 0] }
                bytes += [0, 0]
                return "hex(7):" + bytes.map { String(format: "%02x", $0) }.joined(separator: ",")
            case .dword(let v): return String(format: "dword:%08x", v)
            case .delete: return "-"
            }
        }
        var lines = ["Windows Registry Editor Version 5.00", ""]
        for entry in entries {
            lines.append("[\(entry.key)]")
            for (name, value) in entry.values { lines.append("\(quote(name))=\(encode(value))") }
            lines.append("")
        }
        var data = Data([0xFF, 0xFE])
        data.append(lines.joined(separator: "\r\n").data(using: .utf16LittleEndian)!)
        return data
    }
}
