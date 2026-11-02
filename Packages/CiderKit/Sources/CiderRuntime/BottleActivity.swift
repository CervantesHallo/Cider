import CiderCore
import Darwin
import Foundation






public enum BottleActivity {
    public static func serverDirectory(forPrefix prefix: URL) -> URL? {
        PrefixServer.directory(for: prefix)
    }

    public static func isRunning(prefix: URL) -> Bool {
        PrefixServer.isRunning(prefix: prefix)
    }
}
