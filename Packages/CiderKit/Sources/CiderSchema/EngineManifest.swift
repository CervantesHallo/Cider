import Foundation


public struct EngineManifest: Codable, Equatable, Sendable {
    public var schemaVersion: Int
    public var id: String

    public var flavor: String
    public var channel: String

    public var defaultEligible: Bool?
    public var wine: WineInfo
    public var cpuBackend: String

    public var root: String
    public var requires: Requirements
    public var source: Source


    public var libraryPaths: [String]?

    enum CodingKeys: String, CodingKey {
        case schemaVersion, id, flavor, channel, wine
        case cpuBackend = "cpu_backend"
        case defaultEligible = "default_eligible"
        case root, requires, source, libraryPaths
    }

    public init(id: String, flavor: String = "R", channel: String, wine: WineInfo, root: String, requires: Requirements, source: Source, defaultEligible: Bool? = nil) {
        self.schemaVersion = 1
        self.id = id
        self.flavor = flavor
        self.channel = channel
        self.defaultEligible = defaultEligible
        self.wine = wine
        self.cpuBackend = flavor == "A" ? "fex-arm64" : "rosetta-x86_64"
        self.root = root
        self.requires = requires
        self.source = source
    }

    public struct WineInfo: Codable, Equatable, Sendable {

        public var version: String

        public var tree: String
        public init(version: String, tree: String) { self.version = version; self.tree = tree }
    }

    public struct Requirements: Codable, Equatable, Sendable {
        public var macos: String
        public var rosetta: Bool
        public init(macos: String, rosetta: Bool) { self.macos = macos; self.rosetta = rosetta }
    }

    public struct Source: Codable, Equatable, Sendable {

        public var origin: String
        public var sha256: String
        public init(origin: String, sha256: String) { self.origin = origin; self.sha256 = sha256 }
    }
}
