// swift-tools-version:6.0
import PackageDescription



let package = Package(
    name: "CiderApp",
    platforms: [.macOS(.v14)],
    dependencies: [
        .package(path: "../Packages/CiderKit"),
        .package(path: "../Tools/CiderCommands"),
    ],
    targets: [
        .executableTarget(
            name: "Cider",
            dependencies: [.product(name: "CiderKit", package: "CiderKit"),
                           .product(name: "CiderCommands", package: "CiderCommands")],
            path: "Sources/Cider"
        ),
    ]
)
