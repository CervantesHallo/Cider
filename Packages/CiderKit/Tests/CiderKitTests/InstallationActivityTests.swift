import CiderCore
import CiderRuntime
import CiderSchema
import CiderStore
import Foundation
import Testing
@testable import CiderBottle
@testable import CiderIntegration

private final class ActivityResult: @unchecked Sendable {
    private let lock = NSLock()
    private var value: Swift.Result<Void, Error>?
    func set(_ result: Swift.Result<Void, Error>) { lock.lock(); value = result; lock.unlock() }
    var finished: Bool { lock.lock(); defer { lock.unlock() }; return value != nil }
    var cancelled: Bool {
        lock.lock(); defer { lock.unlock() }
        if case .failure(let error) = value { return error is CancellationError }
        return false
    }
    var succeeded: Bool { lock.lock(); defer { lock.unlock() }; if case .success = value { return true }; return false }
}

private final class ActivityWorker {
    let result: ActivityResult
    private let thread: Thread
    private let cancellation: CommandObservation
    private let onCancel: @Sendable () -> Void

    init(onCancel: @escaping @Sendable () -> Void,
         work: @escaping @Sendable (CommandObservation) throws -> Void) {
        let result = ActivityResult(), cancellation = CommandObservation()
        self.result = result; self.cancellation = cancellation; self.onCancel = onCancel
        thread = Thread { result.set(Swift.Result { try work(cancellation) }) }
        thread.start()
    }

    func cancel() { cancellation.detach(); onCancel() }
    func wait(now: () -> TimeInterval = { ProcessInfo.processInfo.systemUptime }) -> Bool {
        let deadline = now() + 2
        while !thread.isFinished {
            if now() >= deadline { return false }
            Thread.sleep(forTimeInterval: 0.001)
        }
        let completed = result.finished
        return completed && now() < deadline
    }
    var finished: Bool { thread.isFinished }
    var cancelled: Bool { result.cancelled }
    var succeeded: Bool { result.succeeded }
}

private final class ActivityFixture {
    let root = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
    private var workers: [ActivityWorker] = []

    func start(onCancel: @escaping @Sendable () -> Void = {},
               work: @escaping @Sendable (CommandObservation) throws -> Void) -> ActivityWorker {
        let worker = ActivityWorker(onCancel: onCancel, work: work)
        workers.append(worker)
        return worker
    }

    var hasWorkersInFlight: Bool { workers.contains { !$0.finished } }

    @discardableResult
    func close() -> Bool {
        workers.forEach { $0.cancel() }
        let joined = workers.map { $0.wait() }.allSatisfy { $0 }
        #expect(joined, "owned test workers did not finish; fixture directory retained")
        guard joined else { return false }
        do {
            if FileManager.default.fileExists(atPath: root.path) { try FileManager.default.removeItem(at: root) }
        } catch {
            Issue.record(error)
            return false
        }
        return true
    }
}

private final class CompletionError: @unchecked Sendable {
    private let lock = NSLock()
    private var error: Error?
    func set(_ error: Error?) { lock.lock(); self.error = error; lock.unlock() }
    var cancelled: Bool { lock.lock(); defer { lock.unlock() }; return error is CancellationError }
}

@Suite struct InstallationActivityTests {
    private func bottle(_ root: URL, _ subdirectory: String) throws -> Bottle {
        let config = BottleConfig(id: "same-id", name: "owned", createdBy: "tests", createdAt: "owned",
                                  template: .win10_64, engine: .init(id: "none"), locale: .japanese)
        let directory = root.appendingPathComponent(subdirectory)
        try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true)
        return Bottle(config: config, directory: directory)
    }
    private func start(_ bottle: Bottle, in fixture: ActivityFixture, failure: Bool = false,
                       startupGate: DispatchSemaphore? = nil,
                       waitForEntry: (DispatchSemaphore) -> Bool = { $0.wait(timeout: .now() + 2) == .success }) throws -> ActivityWorker {
        let entered = DispatchSemaphore(value: 0)
        let worker = fixture.start(onCancel: { startupGate?.signal() }) { cancellation in
            if let startupGate, startupGate.wait(timeout: .now() + 2) != .success {
                throw CiderError.invalid("test startup gate timed out")
            }
            if cancellation.isDetached { throw CancellationError() }
            try InstallationActivity.perform(in: bottle, onStop: {}) { () throws -> Void in
                entered.signal()
                while !InstallationActivity.isCancelled && !cancellation.isDetached { Thread.sleep(forTimeInterval: 0.01) }
                if failure { throw CiderError.invalid("owned cleanup failure") }
                if cancellation.isDetached { throw CancellationError() }
                try InstallationActivity.checkCancellation()
            }
        }
        guard waitForEntry(entered) else { throw CiderError.invalid("test work did not start") }
        return worker
    }

    @Test func stopDrainsAllMatchingWorkAndPreservesOtherRoots() throws {
        let fixture = ActivityFixture(), root = fixture.root
        defer { fixture.close() }
        let a = try bottle(root, "a"), b = try bottle(root, "b")
        let first = try start(a, in: fixture), second = try start(a, in: fixture), foreign = try start(b, in: fixture)
        #expect(try RecipeInstaller.stoppingInstallations(in: a, timeout: 2) { 17 } == 17)
        try #require(first.wait() && second.wait())
        #expect(first.finished && second.finished && first.cancelled && second.cancelled)
        #expect(!foreign.finished)
        try RecipeInstaller.stoppingInstallations(in: b, timeout: 2) {}
        try #require(foreign.wait())
        #expect(foreign.cancelled)
        #expect(try InstallationActivity.perform(in: a, onStop: {}) { 7 } == 7)
    }

    @Test func cleanupErrorIsNotConvertedIntoStoppedSuccess() throws {
        let fixture = ActivityFixture(), root = fixture.root
        defer { fixture.close() }
        let target = try bottle(root, "a")
        let work = try start(target, in: fixture, failure: true)
        #expect(throws: CiderError.self) { try RecipeInstaller.stoppingInstallations(in: target, timeout: 2) {} }
        try #require(work.wait())
        #expect(work.finished && !work.cancelled)
    }

    @Test func stopBarrierAndUnfinishedCancellationRejectNewWork() throws {
        let fixture = ActivityFixture(), root = fixture.root
        defer { fixture.close() }
        let target = try bottle(root, "a"), entered = DispatchSemaphore(value: 0), release = DispatchSemaphore(value: 0)
        let work = fixture.start(onCancel: { release.signal() }) { cancellation in
            if cancellation.isDetached { throw CancellationError() }
            try InstallationActivity.perform(in: target, onStop: {}) {
                entered.signal()
                guard release.wait(timeout: .now() + 5) == .success else {
                    throw CiderError.invalid("test release timed out")
                }
            }
        }
        try #require(entered.wait(timeout: .now() + 2) == .success)
        var rejectedDuringStop = false
        #expect(throws: CiderError.self) {
            try RecipeInstaller.stoppingInstallations(in: target, timeout: 0.05) {
                do { try InstallationActivity.perform(in: target, onStop: {}) {} }
                catch { rejectedDuringStop = true }
            }
        }
        #expect(rejectedDuringStop)
        #expect(throws: CiderError.self) { try InstallationActivity.perform(in: target, onStop: {}) {} }
        release.signal()
        try #require(work.wait())
        #expect(work.cancelled)
        #expect(try InstallationActivity.perform(in: target, onStop: {}) { true })
    }

    @Test func selfJoinIsRejectedAndScopeAliasesMatch() throws {
        let fixture = ActivityFixture(), root = fixture.root
        defer { fixture.close() }
        let target = try bottle(root, "a")
        let alias = root.appendingPathComponent("alias")
        try FileManager.default.createSymbolicLink(at: alias, withDestinationURL: target.directory)
        let same = Bottle(config: target.config, directory: alias)
        #expect(InstallationActivity.scope(target) == InstallationActivity.scope(same))
        #expect(throws: CiderError.self) {
            try InstallationActivity.perform(in: target, onStop: {}) { try RecipeInstaller.stoppingInstallations(in: target) {} }
        }
    }

    @Test func hostToolChecksCooperativeCancellation() throws {
        let fixture = ActivityFixture()
        defer { fixture.close() }
        let observation = CommandObservation()
        let control = fixture.start(onCancel: { observation.detach() }) { _ in
            Thread.sleep(forTimeInterval: 0.05)
            observation.detach()
        }
        let start = ProcessInfo.processInfo.systemUptime
        #expect(throws: CancellationError.self) {
            try Command.runCancellable("/bin/sleep", ["5"], cancellationRequested: { observation.isDetached })
        }
        #expect(ProcessInfo.processInfo.systemUptime - start < 2)
        try #require(control.wait())
        #expect(control.succeeded)
    }

    @Test func cancellationAndSuccessHaveOneAtomicWinner() {
        for index in 0..<100 {
            let ticket = InstallationActivity.Ticket(scope: "owned-\(index)", onStop: {})
            let completion = CompletionError()
            DispatchQueue.concurrentPerform(iterations: 2) { operation in
                if operation == 0 { ticket.cancel() }
                else { completion.set(ticket.finish(error: nil)) }
            }
            #expect(completion.cancelled == ticket.isCancelled)
        }
    }

    @Test func ownershipSurvivesInnerInstallAndRefreshHandoff() throws {
        let fixture = ActivityFixture(), root = fixture.root
        defer { fixture.close() }
        let target = try bottle(root, "a"), activity = try RecipeInstaller.beginActivity(in: target)
        let refreshEntered = DispatchSemaphore(value: 0), resumeRefresh = DispatchSemaphore(value: 0)
        let nativeStopEntered = DispatchSemaphore(value: 0), lateLaunch = CommandObservation()
        let workflow = fixture.start(onCancel: { activity.cancel(); resumeRefresh.signal() }) { cancellation in
            let result = Swift.Result {
                if cancellation.isDetached { throw CancellationError() }
                try InstallationActivity.perform(in: target, onStop: {}) {}
                refreshEntered.signal()
                guard resumeRefresh.wait(timeout: .now() + 5) == .success else {
                    throw CiderError.invalid("test refresh timed out")
                }
                try activity.checkCancellation()
                lateLaunch.detach()
                try activity.finish()
            }
            if case .failure(let error) = result { try? activity.finish(error: error) }
            try result.get()
        }
        try #require(refreshEntered.wait(timeout: .now() + 2) == .success)
        let control = fixture.start { _ in
            try RecipeInstaller.stoppingInstallations(in: target, timeout: 2) { _ = nativeStopEntered.signal() }
        }
        try #require(nativeStopEntered.wait(timeout: .now() + 2) == .success)
        resumeRefresh.signal()
        try #require(workflow.wait() && control.wait())
        #expect(workflow.cancelled && control.succeeded && !lateLaunch.isDetached)
    }

    @Test func stopBeforeInnerRegistrationIsCancellationRatherThanCleanupFailure() throws {
        let fixture = ActivityFixture(), root = fixture.root
        defer { fixture.close() }
        let target = try bottle(root, "a"), activity = try RecipeInstaller.beginActivity(in: target)
        defer { activity.cancel(); try? activity.finish(error: CancellationError()) }
        let stopEntered = DispatchSemaphore(value: 0)
        let control = fixture.start { _ in
            try RecipeInstaller.stoppingInstallations(in: target, timeout: 2) { _ = stopEntered.signal() }
        }
        try #require(stopEntered.wait(timeout: .now() + 2) == .success)
        do {
            _ = try activity.performing {
                try InstallationActivity.perform(in: target, onStop: {}) { Issue.record("cancelled inner work started") }
            }
            Issue.record("cancelled inner registration succeeded")
        } catch {
            #expect(error is CancellationError)
            try? activity.finish(error: error)
        }
        try #require(control.wait())
        #expect(control.succeeded)
    }

    @Test func completedOwnershipCannotBeReusedForAnotherLaunch() throws {
        let fixture = ActivityFixture(), root = fixture.root
        defer { fixture.close() }
        let target = try bottle(root, "a"), activity = try RecipeInstaller.beginActivity(in: target)
        try activity.finish()
        #expect(throws: CiderError.self) { try activity.checkCancellation() }
        #expect(throws: CiderError.self) { try activity.performing {} }
    }

    @Test func failedStartupPreconditionCancelsAndJoinsBeforeRemovingDirectory() throws {
        let fixture = ActivityFixture(), root = fixture.root
        defer { fixture.close() }
        let target = try bottle(root, "a"), gate = DispatchSemaphore(value: 0)
        #expect(throws: CiderError.self) {
            _ = try start(target, in: fixture, startupGate: gate, waitForEntry: { _ in false })
        }
        #expect(FileManager.default.fileExists(atPath: root.path))
        try #require(fixture.close())
        #expect(!fixture.hasWorkersInFlight)
        #expect(!RecipeInstaller.hasActiveActivity(in: target))
        #expect(!FileManager.default.fileExists(atPath: root.path))
    }

    @Test func completedWorkerObservedAfterDeadlineIsRejected() throws {
        let fixture = ActivityFixture()
        defer { fixture.close() }
        let worker = fixture.start { _ in }
        try #require(worker.wait())
        try #require(worker.finished && worker.result.finished)
        func withoutFinalDeadline(now: () -> TimeInterval) -> Bool {
            let deadline = now() + 2
            while !worker.finished {
                if now() >= deadline { return false }
                Thread.sleep(forTimeInterval: 0.001)
            }
            return worker.result.finished
        }
        var oldReads = 0
        #expect(withoutFinalDeadline(now: { oldReads += 1; return oldReads == 1 ? 0 : 2.001 }))
        #expect(oldReads == 1)
        var reads = 0
        #expect(!worker.wait(now: { reads += 1; return reads == 1 ? 0 : 2.001 }))
        #expect(reads == 2)
    }
}
