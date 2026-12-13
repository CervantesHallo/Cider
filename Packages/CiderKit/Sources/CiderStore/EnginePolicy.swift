import CiderCore
import Darwin
import Foundation



public enum EnginePolicy {
    public static let performancePreviewID = "cider-r-v1-performance-20261213-r1-x86_64"
    private static let performanceComponents = [
        "lib/wine/x86_64-unix/ntdll.so": "b2d58a250c9ce0f2ca10411a0bda8a2edb6b8a4c750c25f23b1985ffe592b00e",
        "bin/wineserver": "10f3d5b601f3f7dc34e2db9a3874d62ae3b55c52759789b43dce512c0cd6b772",
        "lib/wine/x86_64-unix/wine": "726b9386d6a8be6597cc1cb520b2435a7c6b084329c23cc1867d78ca03f0cc85",
        "bin/wine": "2ff01f1847b3d887c3aa33d3ab4e7d8f8c4701289c122560b437d8d01a8c3294",
        "lib/wine/x86_64-unix/winemac.so": "e19a72e1eca8a552122f124ad90a75ec805f8bf8fefd9cd7cad19e3fd22063c7",
        "lib/wine/x86_64-unix/win32u.so": "0a0352e4418a4e406940fbca3ed32e9e19b0b838e5901004fcff60924bbc03be",
        "lib/wine/x86_64-unix/nsiproxy.so": "01f83e3f0d8ce532d9722b8b664464c595c2f0a20513a8b5d57750b5dc11d8b0",
        "lib/wine/i386-windows/ntoskrnl.exe": "d0bb1a8c39d99fc2d1f5823e31b4c99c03fee1474b7d09f5352e68bde47d22c9",
        "lib/wine/x86_64-windows/ntoskrnl.exe": "4564c0217b2175ff1dfea1759867b155cb01af5deeeaf88a6cd77f2e69f59422",
        "lib/wine/i386-windows/d3d11.dll": "01aa7c236be223517e002f41545b47e14f1418c3194f0de641ebc153214fa115",
        "lib/wine/x86_64-windows/d3d11.dll": "de4d0312ae1868b1d16f436132c3617fccfb695389ab56211418b92c50d13bd6",
        "lib/wine/x86_64-unix/winecoreaudio.so": "449e1ddc4e35c9dbd08ccf89320994530ae3c8556488b80863006d90c38754b9",
        "lib/wine/x86_64-unix/winegstreamer.so": "b028b32a2271a818fa66eeebacb08b35b39a89342870005740a5c98fe1f37802",
    ]

    private static func supportsPerformancePreview(_ engine: InstalledEngine) throws -> Bool {
        let expected = CiderPaths.standard().engines.appendingPathComponent(performancePreviewID)
        guard engine.manifest.defaultEligible == false,
              engine.manifest.channel == "experimental", engine.manifest.flavor == "R",
              engine.manifest.root == "engine", engine.manifest.libraryPaths == ["frameworks"],
              engine.directory.path == expected.path,
              engine.directory.resolvingSymlinksInPath().path == expected.path else { return false }
        let attributes = try FileManager.default.attributesOfItem(atPath: engine.directory.path)
        guard attributes[.type] as? FileAttributeType == .typeDirectory,
              (attributes[.ownerAccountID] as? NSNumber)?.uint32Value == geteuid() else { return false }
        for (path, digest) in performanceComponents {
            let file = try FileSafety.child(path, in: engine.wineRoot, rejectSymlinks: true)
            guard try EngineStore.sha256(of: file) == digest else { return false }
        }
        return true
    }

    private static let childPolicyModulePairs: Set<String> = [
        "d41738dba3315d992206f280fa5b0087f6db6077149c17473dbf1ad2a8c48a9a:4286fb870ef5ea4025b32cfa6f36aae9a228a5efb8b1b044b23566459a7dc2c9",
        "a9e5d97fd8596865df93829e93bef843da0bafd137bf0999bc26e7254c5aa4fd:4286fb870ef5ea4025b32cfa6f36aae9a228a5efb8b1b044b23566459a7dc2c9",

        "146c27ac1932ff413fc986991fcf02ef9f1da264897e1fc393a1a764e3654a64:a3d006b5b8a70fc3a833f6876ce8feacdd3d25e43c49533d67b3cc29c27ae4c2",
    ]

    public static func supportsChildPreflight(_ engine: InstalledEngine) throws -> Bool {
        guard engine.manifest.cpuBackend == "rosetta-x86_64" else { return false }
        if engine.manifest.id == performancePreviewID { return try supportsPerformancePreview(engine) }
        let module = try FileSafety.child("lib/wine/x86_64-unix/ntdll.so", in: engine.wineRoot)
        guard FileSafety.exists(module) else { return false }
        let server = try FileSafety.child("bin/wineserver", in: engine.wineRoot)
        guard FileSafety.exists(server) else { return false }
        let pair = try EngineStore.sha256(of: module) + ":" + EngineStore.sha256(of: server)
        let loadingChain: [String: String]
        if childPolicyModulePairs.contains(pair) {
            loadingChain = [
                "lib/wine/x86_64-unix/wine": "12cb5248e71b738f75b85e5a15831c4ae98958f07d356e318a4962ee43c54941",
                "bin/wine": "f7b6346aa0804aed3a6da2438dd2038b5e96a00ae8b2644bb1a15ca078f0740c",
            ]
        } else if engine.manifest.defaultEligible == false,
                  pair == "64547f41796285be95a3feb8b7f0deaf78212d93ee78aa7eb5af7da0a43f4580:7b0cb109f923ab38c8e41d814fc72c36db1ef2364445043ba9fac9f79cf6f565" {



            loadingChain = [
                "lib/wine/x86_64-unix/wine": "9aba79a0c17f0e59d7b57533c2faee077aa60ad625a16666c57ed5956df32ef5",
                "bin/wine": "2b4cf054a5179baca48128bebe62680b5167528c180d3615ab70e19b72c196f9",
            ]
        } else {
            return false
        }
        for (path, hash) in loadingChain {
            guard try EngineStore.sha256(of: FileSafety.child(path, in: engine.wineRoot)) == hash else { return false }
        }
        return true
    }

    public static func requireChildPreflight(_ engine: InstalledEngine) throws {
        guard try supportsChildPreflight(engine) else {
            throw CiderError.invalid("这个引擎的子进程启动策略尚未验证，无法保证阻止不支持的游戏启动。请使用已验证的 Cider 引擎。")
        }
    }
}
