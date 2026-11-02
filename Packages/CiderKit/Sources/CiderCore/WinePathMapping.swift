import Foundation



public enum WinePathMapping {
    public static func windowsPath(forHostPath path: String, prefix: URL) -> String {
        DriveMap(prefix: prefix).windowsPath(forHostPath: path)
    }



    public struct DriveMap: Sendable {
        private let roots: [(drive: String, path: String)]

        public init(prefix: URL) {
            var roots: [(drive: String, path: String)] = [
                ("c", prefix.appendingPathComponent("drive_c").resolvingSymlinksInPath().path), ("z", "/"),
            ]
            let devices = prefix.appendingPathComponent("dosdevices")


            let drives = ((try? FileManager.default.contentsOfDirectory(atPath: devices.path)) ?? []).filter { name in
                name.count == 2 && name.last == ":" && name.first.map { $0.isASCII && $0.isLetter } == true
            }.sorted()
            for name in drives {
                roots.append((String(name.prefix(1)).lowercased(), devices.appendingPathComponent(name).resolvingSymlinksInPath().path))
            }
            self.roots = roots.sorted {
                if $0.path.count != $1.path.count { return $0.path.count > $1.path.count }
                return $0.drive < $1.drive
            }
        }

        public func windowsPath(forHostPath path: String) -> String {
            let resolved = URL(fileURLWithPath: path).standardizedFileURL.resolvingSymlinksInPath().path


            let root = roots.first {
                resolved == $0.path || resolved.hasPrefix($0.path == "/" ? "/" : $0.path + "/")
            }!
            let suffix = resolved.dropFirst(root.path == "/" ? 0 : root.path.count)
            return root.drive.uppercased() + ":" + (suffix.isEmpty ? "\\" : suffix.replacingOccurrences(of: "/", with: "\\"))
        }
    }
}
