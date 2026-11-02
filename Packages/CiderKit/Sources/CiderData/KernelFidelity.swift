import Foundation









public struct KernelFidelity: Codable, Sendable, Equatable {


    public enum Reachability: String, Codable, Sendable {
        case faithful
        case partial
        case unreachable
    }


    public enum Disposition: String, Codable, Sendable {
        case implemented
        case honestFailure = "honest_failure"
        case needsImplementation = "needs_implementation"
    }


    public enum Severity: String, Codable, Sendable {
        case implemented
        case honestFailure = "honest_failure"
        case deceptiveSuccess = "deceptive_success"
        case missing
    }

    public struct Entry: Codable, Sendable, Equatable {
        public var symbol: String
        public var dll: String
        public var location: String
        public var wineBehaviour: String
        public var windowsContract: String
        public var reachability: Reachability
        public var disposition: Disposition
        public var severity: Severity
        public var notes: String?

        enum CodingKeys: String, CodingKey {
            case symbol, dll, location, reachability, disposition, severity, notes
            case wineBehaviour = "wine_behaviour"
            case windowsContract = "windows_contract"
        }
    }

    public var schema: String
    public var revision: Int
    public var generatedFrom: String
    public var audited: String
    public var wineModelConstraints: String
    public var ndisSummary: String?
    public var wdfStatus: String?
    public var upstreamMovement: String?
    public var entries: [Entry]

    enum CodingKeys: String, CodingKey {
        case schema, revision, audited, entries
        case generatedFrom = "generated_from"
        case wineModelConstraints = "wine_model_constraints"
        case ndisSummary = "ndis_summary"
        case wdfStatus = "wdf_status"
        case upstreamMovement = "upstream_movement"
    }

    public func entry(for symbol: String) -> Entry? { entries.first { $0.symbol == symbol } }



    public var deceptive: [Entry] { entries.filter { $0.severity == .deceptiveSuccess } }


    public var unreachable: [Entry] { entries.filter { $0.reachability == .unreachable } }
}

public enum KernelFidelityPolicy {

    public static func violation(in matrix: KernelFidelity) -> String? {
        var seen = Set<String>()
        for e in matrix.entries {
            let id = "\(e.dll)!\(e.symbol)"
            guard seen.insert(id).inserted else { return "duplicate entry for \(id)" }


            if e.reachability == .unreachable && e.disposition != .honestFailure {
                return "\(id) is unreachable in Wine's driver model but dispositioned "
                     + "\(e.disposition.rawValue); the only honest option is honest_failure"
            }
            if e.reachability == .unreachable && e.severity == .implemented {
                return "\(id) is unreachable but recorded as already implemented"
            }

            if e.disposition == .implemented && e.severity != .implemented {
                return "\(id) is dispositioned implemented but the tree records it as "
                     + "\(e.severity.rawValue)"
            }
        }
        return nil
    }
}
