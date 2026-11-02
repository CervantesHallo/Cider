import Foundation



public struct CiderResources: Sendable {
    private let overrideData: URL?
    private let bundledData: URL?
    private let checkoutData: URL
    private let installedData: URL
    private let currentDirectory: URL

    public init(environment: [String: String] = ProcessInfo.processInfo.environment,
                bundledResources: URL? = CiderResources.mainBundleResources,
                currentDirectory: URL = URL(fileURLWithPath: FileManager.default.currentDirectoryPath),
                installedData: URL = URL(fileURLWithPath: "/Applications/Cider.app/Contents/Resources/data")) {
        self.currentDirectory = currentDirectory

        self.overrideData = environment["CIDER_DATA"].flatMap { path in
            path.isEmpty ? nil : Self.fileURL(path, relativeTo: currentDirectory)
        }
        self.bundledData = bundledResources?.appendingPathComponent("data", isDirectory: true)
        self.checkoutData = currentDirectory.appendingPathComponent("data", isDirectory: true)
        self.installedData = installedData
    }



    public static var mainBundleResources: URL? {
        Bundle.main.bundleURL.pathExtension.lowercased() == "app" ? Bundle.main.resourceURL : nil
    }




    public func engineIndexURL(explicitIndex: String? = nil) -> URL? {
        if let explicitIndex { return Self.fileURL(explicitIndex, relativeTo: currentDirectory) }
        if let root = overrideData ?? bundledData { return root.appendingPathComponent("engines/index.json") }
        return [checkoutData, installedData].map { $0.appendingPathComponent("engines/index.json") }
            .first { FileManager.default.fileExists(atPath: $0.path) }
    }



    public func compatDirectories(paths: CiderPaths) -> [URL] {
        var roots = bundledData.map { [$0] } ?? [installedData, checkoutData]
        roots.append(paths.appSupport.appendingPathComponent("Data", isDirectory: true))
        if let overrideData { roots.append(overrideData) }
        return roots
    }

    private static func fileURL(_ path: String, relativeTo directory: URL) -> URL {
        URL(fileURLWithPath: (path as NSString).expandingTildeInPath, relativeTo: directory).standardizedFileURL
    }
}
