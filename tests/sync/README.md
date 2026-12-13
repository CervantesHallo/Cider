# macOS WaitAll acceptance fixtures

These programs exercise the Wine 11.18 candidate chain recorded in
`engine/porting/r-v1-inputs.json`. They do not select a product engine or change a
user bottle. See research77 for the measured build, source hashes and results.

Optional candidate0110 also has `msync-waiter-hint.c`. Build it against the exact
applied `wine/msync_waiter_hint.h` and paired coordinator header using the native
flags below. It exercises real shared Darwin ulock park/wake after a forced
payload ABA, observes the exact reader's kernel wait state, checks concurrent
single/multi hint balance and sticky fallback, and checks cleanup. Run it in an
owned temporary directory with an outer deadline; its own 20-second alarm kills
only its test process. Mutations that erase active counts, erase singles while
clearing MANY, or lose sticky fallback must fail. This is helper/kernel evidence,
separate from Wine/Windows API equivalence and the candidate's own runtime hour.

## Programs and evidence boundaries

| File | Scope |
| --- | --- |
| `waitall.c` | Actual Win32 calls in PE32/PE32+: not-ready/ready mixed objects, 8/64-object waits, APC priority, abandoned mutexes, named and duplicated handles, concurrent permit accounting, fixed-duration random pressure, and benchmarks. |
| `waitall-lifecycle.c` | Actual suspend/context/resume/terminate, owned child creation/reaping, and repeated killed WaitAny waiters. |
| `event-lifecycle.c` | Reuses one manual-reset event across bounded owned-thread termination and fresh-worker wake rounds. Confirms reaping and closes owned handles; ready/live does not prove internal wait registration. |
| `waitall-processes.c` | Four actual self child Wine processes with four role threads each, named shared objects, atomic counters and final permit accounting; bounded owned Job cleanup. |
| `msync-coordinator.c` | Includes the **production** Darwin coordinator header. Tests interrupted commits, notification recovery, stale helpers, stopped live owners, killed contenders and thread/process concurrency. This is not Wine API or Windows equivalence evidence. |
| `msync-single-waiter.c` | Candidate0118's exact production hint helpers: collision, saturation, fork, conservative process-death residue, owned cleanup and a real Darwin ulock payload ABA. Native helper evidence, separate from Wine and Windows equivalence. |
| `msync-ready-clean.c` | Candidate0120's production try-clean helper with constructed journal states and a guarded kernel wake. |
| `msync-ready-frame.c` | Exact extracted native frame functions, explicit Wine/reference/control doubles and 28 owned pthread cases including pending cancellation. |
| `msync-ready-event.c` | Exact extracted ready-event function with explicit doubles and a constructed epoch-retirement interleaving. |
| `extract-ready-source.py` | Reads an explicitly selected applied Wine source, extracts exact function bytes and records source/header/harness hashes. Does not build or run code. |
| `darwin-cancel-boundary.c` | Self-owned native queued-cancellation observations around pre-resolved raw ulock wake and sched_yield, with a known read cancellation-point control. Not Wine, signal-safety or release-wide proof. |
| `msync-set-event.c` | Exact extracted SetEvent/notify/finish/frame plus the production coordinator, explicit Wine/Mach doubles, queued cancellation and recovery control-boundary checks. |
| `msync-late-park.c` | Exact extracted late publication/raw wait/removal with production hints, actual own-kernel park/wake, explicit timeout/control/admission doubles, and full compiled-input binding in the run record. |
| `stats-snapshot.c` | Reads the actual pump's seqlock counters and kernel process resource observations. A missing/disabled snapshot is unavailable, not zero occupancy. |
| `owned-processes.swift` | Uses production process identity and prefix checks to observe/stop only the owned laboratory. Never spawns Wine. |
| `policy-probe.c` | Negative child-launch check using a copy of this harmless fixture named `C:\CiderTests\yuanshen.exe` in an otherwise empty laboratory. Never point it at an installed game. |
| `run-mac.py` | Invokes the laboratory's packaged `ciderctl` through its actual GUI/XPC spawner, records exact native-module and EXE hashes, validates completion, and performs bounded timeout cleanup. |
| `live-hint-reap.c` | Controlled owned Win32 thread termination with nonce/round commands. Ready/join alone are not native-registration evidence. |
| `run-live-hint-reap.py` | Observes real 0/1/0 hints and native mapping records through an existing private GUI/XPC lab; cannot run over an active hour or held lab lock. |
| `check-live-hint-observer.py` | Pure observer fault doubles, separate from actual Wine/native validation. |

## Build

Live-registration observation is a separate diagnostic image: apply
`engine/porting/wine-11.18/experiments/0124-live-hint-observation.patch` after
candidate0123, and use `WINEMSYNC_TRACE_WAIT=1`, `WINEMSYNC_STATS=1` in the owned
lab. Keep production filtering of protected `CIDER_*` overrides. Build
`live-hint-reap.c` with the existing per-architecture mingw flags. Prepare exact
diagnostic engine/build records in the artifact directory and a distinct empty
bottle. `run-live-hint-reap.py --root <owned-lab> --artifacts <diagnostic-artifacts>
--bottle <owned-name> --arch <i686|x86_64> --rounds 64 --label <unique-label>` uses
only the packaged GUI/XPC path. No normal or logged-in Steam clone is accepted.
`stats-snapshot <coord-file> --hint <index>` returns an atomic selected bucket
only for a layout compiled with hints; availability false/missing is not zero.
The intentional missing-unwind image is accepted only as a rejected negative
control, with `--expected-leak`. Neither trace image inherits the original
candidate's performance or hour acceptance. See research84 for the precise
boundaries and retained preparation failures.

For optional candidate0123, prepare `--part late-park --source <applied-msync.c>`
into an owned existing output directory, then compile `msync-late-park.c`
against that directory and the exact magic7 coordinator header. It uses the same
native flags/session/deadlines as the SetEvent fixture. Bind the actual fixture,
extracted body, frame where used, and coordinator header hashes before/after
build and run. Readiness probes remain separate from acquisition and Wine proof.
The retry-expiration cases construct timeout-double expiration; the late-owner
expiry uses real elapsed time. Pending cancellation is delivered after explicit
cleanup; this is not Wine-signal-driven removal evidence. No rescue wake hides
failed native parking. Parent quiescence is checked after join, while the worker
asserts only that it does not still own the coordinator.


For optional candidate0122, prepare one existing output directory twice with
`extract-ready-source.py`: `--part frame --source <applied-sync.c>` and
`--part set-event --source <applied-msync.c>`, each with that `--output-dir`.
Compile `msync-set-event.c` against the generated headers and the exact applied
`wine/msync_coord.h`, using the native flags below for both architectures.
Use a fresh owned session with a 35-second outer deadline; its own alarm is
25 seconds. Constructed recovery sends use a real private-pipe read cancellation
point and must expose control depth0 while retaining the full cancellation mask.
The event double retains real field offsets and eight-byte atomic alignment.
Exact helper tests do not replace Wine, signal or Windows reference results.

For `darwin-cancel-boundary.c`, use the existing macOS15.4 SDK, deployment14,
`-std=c11 -O2 -g -Wall -Wextra -Werror`, separately for arm64 and x86_64.
It requires a fresh owned session/process group (`Popen(start_new_session=True)`),
has a 25-second self alarm, and needs an outer deadline of 35 seconds with owned
group termination/reaping. The real-waiter case requires the target wake and
waiter to return successfully before any rescue wake. Resolve/prewarm observations
do not establish first-binding behavior or the safety of surrounding Wine code.

Use the project's existing GCC mingw-w64 frontends, separately for `i686` and
`x86_64`, with `-O2 -g -Wall -Wextra -Werror`. Output names expected by the driver
are `waitall-{arch}.exe` and `waitall-lifecycle-{arch}.exe`. No new compiler is
required. `policy-probe.c` is an independent PE executable.

Compile `event-lifecycle.c` with those same per-architecture flags into
`event-lifecycle-{arch}.exe`. Select `--suite single-event --mode correctness
--iterations 64 --stats`. The supported bound is 1..256 rounds. The driver
requires all requested terminate/wake/context rounds, exact created/reaped counts
and no emergency cleanup termination. Each API join retains its 5000 ms bound.

For optional candidate0118, build `msync-single-waiter.c` against its exact
magic7 `wine/msync_coord.h`, separately for native arm64 and x86_64. Like the
coordinator it needs a fresh owned directory and process session, plus an outer
deadline; its own watchdog is 120 seconds. Usage is `fixture <owned-dir> all`.
Never test mutations in an installed engine. The additional hash buckets are
conservative hints, not kernel waiters or object references. `stats-snapshot.c`
compiled with this header explicitly marks its bucket aggregates as noncoherent;
a missing mapping is unavailable. An old-format reader must reject this layout.

For optional candidate0120, prepare a fresh owned output directory and extract
from the actual applied source before each architecture's build:

```sh
python3 tests/sync/extract-ready-source.py --part frame --source "$WINE/dlls/ntdll/unix/sync.c" --output-dir "$FRAME_OUT"
python3 tests/sync/extract-ready-source.py --part event --source "$WINE/dlls/ntdll/unix/msync.c" --output-dir "$EVENT_OUT"
```

Compile the corresponding `msync-ready-frame.c` / `msync-ready-event.c` with
`-std=c11 -O2 -g -Wall -Wextra -Werror -pthread`, the selected architecture and
SDK15.4, plus `-I` for the extracted directory and exact Wine include directory.
The clean helper only needs the Wine include directory. Run in a fresh process
session with a bounded outer deadline. The frame helper also has its own
25-second alarm and must complete/join all 28 workers; never disable assertions.
It uses an explicit cancellation point after all modeled obligations drain.
Nested cases have no pending request; pending nonterminal cases are separate.
These tests exercise real pthread cancellation and exact selected functions,
with clearly declared native test doubles. They do not establish actual Wine
signal dispatch, full API/Windows equivalence, or performance acceptance.

Candidate0121 additionally supplies a bounded owner helper (1..512 attempts).
The extractor recognizes its native ready-function budget argument while still
supporting0120's one-argument function. Native clean/event cases check zero and
oversize budgets and real acquisition; the original single-attempt helper stays
available. The Wine zero-timeout caller must still request one attempt. A spin
count is an instruction-attempt bound, not a wall-clock timeout guarantee.

Build `waitall-processes.c` with the same per-architecture C flags into
`waitall-processes-{arch}.exe`. Invoke it through the driver with
`--suite processes --mode correctness --iterations 100000`. This checks actual
Wine client/server sharing; it is separate from native-header process tests.

Build the native helpers with the pinned macOS 15.4 SDK and the candidate source
include directory. `msync-coordinator.c` and `stats-snapshot.c` use
`-arch x86_64 -O2 -g -Wall -Wextra -Werror`; run under Rosetta on Apple Silicon.
The coordinator executable **requires a fresh process session**, for example
Python `Popen(..., start_new_session=True)`. Its independent 120-second watchdog
can kill only that verified private session/group. The outer runner must retain
a bounded deadline, kill/reap that same owned group on failure, and reject a
missing completion marker. All normal/failure teardown precedes its final JSON.

When validating optional candidate0106, add `-DCIDER_TEST_MSYNC_SNAPSHOT` when
building `msync-coordinator.c` against its exact paired header. This enables
snapshot owner/state/sequence/epoch rejection cases alongside the recovery and
concurrency cases. Omit the define for older headers. Separately mutated header
copies must be rejected; never mutate the installed candidate to test a negative.

For optional candidate0108, use `-DCIDER_TEST_MSYNC_DEFER_NOTIFY` instead. It
records whether any notification callback ran under its executor's owner and
requires actual notifications. The original under-owner header is a negative
control for this **new scheduling invariant**, not evidence that its Windows
semantics were incorrect. Also reject isolated headers omitting recovered wakes
or the stale-helper sequence guard; retain native teardown evidence.

Compile `owned-processes.swift` against the same laboratory app's CiderKit
modules. Do not replace it with process-name matching or a global `wineserver -k`.

For optional candidate0109's version5 header, combine
`-DCIDER_TEST_MSYNC_TAGGED_DECISION -DCIDER_TEST_MSYNC_DIRECT_FINISH`
with `-DCIDER_TEST_MSYNC_DEFER_NOTIFY`. The native harness reads the actual tagged
phase/serial, invokes the production direct finish, and ends with a constructed
maximum-serial input in a real child. It requires fatal rejection before payload
write or wrap and never resets that serial. Omit the tagged/direct defines for
older headers. Reject isolated variants that clear before notifying, omit the
version guard or callbacks, or allow serial wrap. The delivery-entry crash runs
even if a broken header already cleared its phase, exposing lost notifications.

## Owned laboratory

Prepare a fresh `waitall-mac-*` directory with an `owner.json` whose `root` is its
absolute canonical path. Inside it keep:

- `source/out/Cider.app`: a separately signed copy of the app built from copied
  sources, with a distinct bundle identifier/preferences domain;
- `private-home`: the sole `CIDER_HOME`, containing only empty test bottles;
- the compiled helpers and fixtures named above;
- `runs/`: immutable per-run result records and references to raw session logs.

The private app binds only explicitly recorded native ntdll/wineserver pairs and
loader hashes, additionally restricted to this laboratory root. Production
`EnginePolicy` stays unchanged. Package complete, matching Wine runtimes; mixing
old CrossOver native modules with new Wine PE modules is invalid. Record source,
compiler/SDK, artifacts and initial user-app/bottle/budget hashes. The engine id
must start with `cider-lab-`. Never clone a logged-in Steam bottle. Provision
Wine Mono before bootstrap so its installer dialog cannot masquerade as a wait
deadlock. The actual accepted laboratory and private binding are recorded in the
research evidence; this driver deliberately does not create trust bindings.

`sync` is a bottle setting fixed before server launch. The server comparison must
use the **same native pair** as the candidate, in a separate empty bottle with
`settings.sync = "server"`; do not toggle it per command. Statistics must likewise
be enabled on the first server launch, then verified from the real shared file.

## Run

```sh
python3 tests/sync/run-mac.py --root "$LAB" --bottle "$BOTTLE" --arch x86_64 --mode correctness
python3 tests/sync/run-mac.py --root "$LAB" --bottle "$BOTTLE" --arch i686 --suite lifecycle --mode correctness --iterations 64 --stats
python3 tests/sync/run-mac.py --root "$LAB" --bottle "$BOTTLE" --arch x86_64 --mode stress --iterations 100000 --threads 8 --stats
python3 tests/sync/run-mac.py --root "$LAB" --bottle "$BOTTLE" --arch x86_64 --mode duration --iterations 3600 --threads 8 --stats --timeout 3720
python3 tests/sync/run-mac.py --root "$LAB" --bottle "$BOTTLE" --arch x86_64 --mode bench --iterations 250000 --threads 4
```

Every run compares the host activity clock with wall time. Sleep or an
unexplained clock gap in either direction invalidates the run and stops only the
owned laboratory, including short lifecycle runs whose guest checks passed.
The record preserves guest checks separately from timing validity; a clock gap
does not establish an engine deadlock. An elapsed guest hour alone is
insufficient for continuous pressure. Locking the screen is
compatible with this command path. Closing a MacBook lid can suspend it despite
an idle-sleep assertion, so a continuous run requires an awake Mac.

Formal performance may use either AC or battery power with low-power mode off.
Declare one power condition for the whole cohort and check it before/after every
run. Do not append battery measurements to an incomplete AC cohort. Preserve
interrupted/invalid trials and their original files.

The current benchmark source uses acquire-only reads for its cancellation flag;
it does not change the stress or lifecycle programs. To retain an already frozen
v3 EXE, compile the new benchmark into `waitall-bench-v4-{arch}.exe` and select
`--benchmark-fixture v4`. Default `v3` selects the legacy `waitall-{arch}.exe`
filename in the prepared lab. These labels select artifact slots: bind the exact
EXE/source hashes for every comparison rather than infer a version from a name.

Run serially. Do not compile, profile or run pressure workloads alongside a
performance comparison. Freeze repetition count/order before measurement and
retain all results. Benchmark records distinguish:

- actual sampled **event signal-to-peer-return latency**, including timestamp
  handoff overhead, with no subtraction; the peer is not guaranteed blocked;
- actual sampled **four-API round-trip latency**;
- per-batch timing distributions, which are **not** individual latency tails;
- aggregate operation counts, including the longer private-CS attribution loop.

Process handle counts alone are not pump occupancy/leak evidence. Check the pump
allocation/free balance and baseline across termination rounds, long-run current
occupancy, fallback use, producer identity/resources, and final owned-process
cleanup. Neither these fixtures nor a performance threshold passing establishes
full M1, Windows kernel equivalence, or a Steam/game compatibility verdict.

The v3 benchmark uses a fixed 16,000,000 private-CS warmup iterations per worker
and 1024 times the requested measurement iterations for this attribution control.
Other workloads retain 1024 warmup iterations (or fewer for a smaller workload).
These actual counts are emitted in the benchmark metadata. Retain earlier v2
control/latency results separately; a longer control is not a threshold change.
### Payload-store interruption for cached-slot candidates

The coordinator fixture maps each slot on a distinct real shared page. Only the
owned child protects slot2 as read-only. The production header's actual second
payload store faults through SIGSEGV/SIGBUS after the first store; the parent
keeps its writable mapping and checks recovery. The handler checks the fault
address/phase and uses only async-signal-safe operations. It never logs,
allocates, waits, recovers, or returns to the faulting store. No production-header
hook or repeated slot callback is needed.

The filtering case checks payload/notification order after unchanged entries
are removed, retains an unchanged entry that owes a notification, and rejects a
new journal serial for an entirely unchanged non-notifying commit. Candidate0111
only caches normally pinned slot addresses inside one owner-held commit;
recovery resolves its own mappings. Native checks do not replace Wine runtime,
continuous-pressure, or performance acceptance. The candidate remains optional.

The count1 fixtures protect slot1 for a real payload-store fault and kill at
notification entry. They also construct an unpublished CLEAN metadata input
(explicitly not an observed interrupted copy), exercise queued delivery, and
check unchanged/empty/same-value-notifying commits. Both COMMITTED and APPLIED
recovery are permitted at notification interruption; required effects/wakes
must actually complete. Candidate0115 keeps the multi-entry implementation and
recovery unchanged. Candidate0116 reuses the existing native thread identity;
its header is identical, so header evidence can be reused only with that exact
hash, while its actual caller/runtime validation remains separate.

For failure diagnosis only, compile `waitall-lifecycle.c` into the separate
`waitall-lifecycle-diag-{arch}.exe` slot and select
`--suite lifecycle --mode correctness --lifecycle-fixture timeout-diagnostic`.
The original 5000 ms child-readiness check fails before an optional 10 second
capture window begins. Late readiness never changes that failed check; the
standard fixture and its frozen executable remain unchanged. Diagnostic marker
rows are retained in the run record. Neither a diagnostic pass nor a later
retry replaces an earlier acceptance failure.

The monitor only reports interruption; the main thread owns submission and
cleanup. On a timeout or clock gap it first reaps the CLI, then uses the
helper's `stop-runtime` mode: confirm the exact private laboratory GUI has
terminated, drain its Wine processes, and require two empty observations. This
prevents a request paused in the GUI from spawning after a cleanup snapshot.
The helper only accepts the owned app path and a laboratory bundle identifier;
it does not stop the user's normal Cider app. Check
`interruptionCleanup.confirmed`; errors do not establish that cleanup finished.
Each request has a fresh `WAITALL_RUN_ID`, matched against the exact bottle and
engine in its session manifest. This binds the log even if the interrupted
`--wait` client never printed its final log path. Partial client output and
failure markers remain available; a missing end marker is explicitly recorded
as an incomplete diagnostic capture.

## IOCP packet benchmark

Build `sync-iocp-bench.c` for i686 and x86_64 with the same MinGW toolchain
and flags `-std=c11 -O2 -Wall -Wextra -Werror`. The guest takes
`--threads 2`, `--threads 4` or `--threads 8` and requires a fresh
`WAITALL_RUN_ID` of 16 lowercase hexadecimal digits. Use the packaged CLI
in an owned bottle with its configured sync mode and an external deadline.
Require successful guest exit and a matching session and launch receipt.

Each worker pair exchanges requests and replies on two dedicated completion
ports, each with a concurrency limit of one. It checks every completion key,
sequence and token, joins the workers and verifies that every queue is empty.
After 256 warmup rounds each pair records 4,096 round trips. Each trip saves
the QPC readings before posting the request, after dequeue, before posting
the reply and after receiving it. The single-packet distribution combines
both directions. Throughput divides the measured packet count by the span
from the earliest worker start to the latest finish. The gate interval
and any external CPU samples have wider boundaries.

Pass the JSON lines after separately checking the bottle's startup messages
to `read_iocp_bench(payload, bits, threads, nonce)` in
`iocp_bench_validation.py`. Run `python3 -B tests/sync/test_iocp_bench_validation.py`
from the repository root to check parsing, clock order and incomplete logs.
This measures software-posted packets. Shared-port contention, file or pipe
I/O and mixed waits require separate fixtures.

## Overlapped pipe benchmark

Build `sync-pipe-bench.c` with the compiler, flags, thread counts and
`WAITALL_RUN_ID` rules used above. Each worker pair uses two one-way
message pipes. All reads must start pending. Every 64-byte payload encodes
its sender and sequence number. Check the return status and byte count of
every transfer, wait for worker exit and verify that no unread bytes remain.

The default receive wait uses `WaitForMultipleObjects` on an auto-reset
event, a synchronization timer and the manual read-completion event.
Only index 2 can win during the packet exchange. The event and timer
are exercised independently before warmup and after the measured batch.
Append `--completion-only` to `--threads N` to wait on the same read
completion event alone, at index 0, using the same API and binary.
The per-packet clock starts immediately before the write and stops after
the receiving wait returns. Validation and preparation for the next read
can contribute to the round-trip clock. Pending write counts include warmup.

Use `read_pipe_bench(payload, bits, threads, nonce, completion_only=False)`
from `paired_bench_validation.py` on the guest JSON stream. Set the final
argument explicitly for the single-handle control. The same test command
as above covers both protocols, including mixed-up labels, timing bounds
and incomplete reads. The IOCP entry point remains available through
`iocp_bench_validation.py`.

## Suspended thread contexts

Build `sync-thread-context.c` for i686 and x86_64 with the flags above.
Use `--exercise`, a fresh 16-character lowercase hexadecimal
`WAITALL_RUN_ID`, an owned test bottle and a bounded launcher. Each of
two workers starts suspended and performs 16 rounds of nested suspension.
The fixture gets the thread context, writes the original control and
integer state back, then compares the instruction and stack pointers and
selected integer registers. The inner resume must leave the counter
stationary. The outer resume must restore progress except in the last
round of the second worker, which exits by termination while suspended.

Require matching nonce, bitness, step sequence and worker ID, normal
exit code 71, suspended termination code 83, both joins and a complete
log. The same-value round trip leaves changed register values, vector and
debug registers and competing context observers for separate tests.

## Mixed waitable timers

Build `sync-timer-bench.c` for i686 and x86_64 with the same MinGW flags as
the IOCP fixture. Pass `--threads 2`, `--threads 4` or `--threads 8` plus a fresh
`WAITALL_RUN_ID` in the environment. Use the packaged CLI with an outer deadline
and check its launch and session receipts.

Each worker owns an auto-reset event, a synchronization timer and a manual
timer. It alternates timers, offset by worker index. Each iteration arms a
one-shot 1 ms relative timer, then waits for either the event or the timer.
The ordinary event remains idle during measurement. Checks before warmup and
after the final gate cover both indices, consumption, manual state retention
and cancellation after expiry. There are 64 warmup and 2,048 measured waits
per worker. Results from the two reset types can be inspected separately.

The four QPC readings are taken before and after setting the timer and before
and after waiting. `read_timer_bench(payload, bits, threads, nonce)` in
`timer_bench_validation.py` consumes the guest JSON after verified startup
lines have been removed. The two nominal deadline differences use the start
and return of the setting call as separate origins. They retain negative
values. They do not directly measure the server's timer firing time or its
wake delivery latency. Throughput uses the earliest worker start through
the latest finish. Run `python3 -B -m unittest discover -s tests/sync -p 'test*.py'`
from the repository root for the validation tests.

## Timer state transitions

Build `sync-timer-state.c` for both guest architectures using the MinGW flags
above. Pass `--observe` and a fresh `WAITALL_RUN_ID` through the packaged CLI.
The fixture creates a fresh timer for each trial and queries expiry without
waiting on the timer. It exercises fresh setup, expiry, cancellation after
expiry, rearming before and after signal consumption and rearming after the
first expiry of a timer requested with a period. It does not test recurrence.

After checking session identity and startup lines, use
`read_timer_state(payload, bits, nonce)` in `timer_state_validation.py`.
Reject malformed records and ambiguous observation windows. Require no
`waitErrors` for the mixed wait contract. Inspect `queryDifferences`
separately for inconsistent query results. A successful guest exit means
the probe completed and does not by itself establish correct behavior.

## Cross-thread timer queries

Build `sync-timer-query.c` for i686 and x86_64 with the same MinGW flags.
Use `--query` and a fresh `WAITALL_RUN_ID` in an owned bottle. Check the
guest exit status, request identity and all 64 rounds per reset type.
The main thread uses a query-only handle. A second thread waits on a
synchronize-only handle, which must reject a timer query with access denied.

Repeated reads before releasing the waiter must preserve the signal.
Between release and acknowledgment either state is possible for an
auto-reset timer. Once the waiter acknowledges consumption, queries and
polls must both report an unsignaled auto-reset timer. A manual timer
must remain signaled throughout these checks, including after cancellation.
Rearming to a distant deadline must clear the signal. A completed log from
an older engine can still show an incorrect query value after consumption.

Pass the verified guest JSON stream to `read_timer_query(payload, bits, nonce)`
in `timer_state_validation.py`. Check `queryDifferences` for mismatches.
For a valid auto-reset timer either observation during the handoff is allowed.
The manual timer must stay signaled even before the acknowledgment.

## Thread and process handles in mixed waits

Build `sync-handle-bench.c` with the MinGW settings above for each guest
architecture. Use `--thread` or `--process` through the packaged CLI in a
private bottle with a fresh 16-digit lowercase hexadecimal `WAITALL_RUN_ID`.
The parent creates the child command internally. The test uses a suspended
target, a ready gate and a separate release event. The first element in
each wait set is a private auto-reset event. The target must return at
index one. Once both are ready, index zero must win and the target must
still be signaled on a subsequent wait.

Each session has eight persistent workers with 2, 4 and 8 active waiters
in that order. Each phase uses 512 threads or 16 processes as successive
targets. Target IDs can repeat across generations. Validate the exit code,
session identity and bootstrap first. Pass the remaining JSON lines to
`read_handle_bench(payload, bits, kind, nonce)` in `handle_bench_validation.py`.

`createdToEntry` starts when creation returns. It includes assignment to the
job for a process. `fromLeave` begins before the target publishes its ticket
and exits. A waiter signals readiness before it timestamps the actual wait.
Keep the counts of late starts. This interval includes exit and scheduling.
`verify` includes the workers' event checks and the parent's exit checks.
`close` covers all three handles for a child. Inspect the number of targets
and sample counts alongside the nearest-rank percentiles. In a process
phase the 99.9th percentile of the return intervals is always the maximum.

## NT multi-object deadlines and polling

Build `sync-wait-clock.c` for i686 and x86_64 with the MinGW settings above.
Use the packaged CLI, a private bottle and a fresh 32-character lowercase
hexadecimal `WAITALL_RUN_ID`. Verify startup lines, the session and exit
status, then pass the JSON bytes to
`read_clock(payload, bits, mode, nonce)` in `wait_clock_validation.py`.

- `--verify` uses mode `verify`. It checks WaitAll and WaitAny timeout
  results, ready indices, consumption and preservation of a semaphore
  after an unsuccessful WaitAll. Inspect each measured duration against
  its nominal request separately. The return status alone cannot establish
  timeout accuracy. The delayed signaler can run before the wait begins.
- `--bench` uses mode `bench`. Eight persistent workers run in groups of
  two, four and eight. Each shape measures 1,024 calls per active worker.
  The result includes the intersection of the workers' intervals in
  `overlapNS`. Keep missing intersections in the raw results and report
  their frequency. They do not demonstrate simultaneous execution.
- For the independent eight-worker run, copy `sync-wait-clock.c`,
  `wait_clock_validation.py` and `paired_bench_validation.py` into a new
  temporary directory. Apply `sync-wait-clock-wide.patch` there with
  `patch -p1 -F0` reading the patch on standard input. Build the patched
  source as `sync-clock-wide-<arch>.exe`, pass `--bench` and use mode
  `wide` with the patched parser. Each shape uses a common release event.
  Each worker performs 16,384 waits and stores every eighth timing.
  Rates use all calls. Percentiles use the 2,048 retained samples per
  worker. Keep this run separate from the three short stages.

For external thread accounting, bind the complete nonce to the session
and use only the first 16 digits in the native worker names. Confirm the
same process generation and kernel thread IDs at both ends. CPU spans
cover all eight shapes and control events in the stage.
