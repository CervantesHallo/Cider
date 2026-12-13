import json
import re

from paired_bench_validation import _check, _fields, _percentiles, _positive, _require


_HZ = 10_000_000


def _summarize(rows):
    first = rows[0]["ticks"][0]
    last = rows[-1]["ticks"][-1]
    spans = []
    wait = []
    returns = []
    after_release = after_leave = 0
    for row in rows:
        a, b, c, d, e, f, g, h = row["ticks"]
        stamps = [w[2] for w in row["waiters"]]
        lo, hi = min(stamps), max(stamps)
        spans.append((b - a, c - b, d - c, e - d, f - e, lo - f, hi - f,
                      hi - lo, g - hi, h - g, h - a))
        for _, start, end in row["waiters"]:
            after_release += start >= e
            after_leave += start >= f
            wait.append(end - start)
            returns.append(end - f)
    keys = ("create", "createdToEntry", "readyAck", "arm", "releaseToLeave", "firstReturn",
            "lastReturn", "fanout", "verify", "close", "lifetime")
    phases = {k: _percentiles(v, _HZ) for k, v in zip(keys, zip(*spans))}
    return dict(n=rows[0]["n"], targets=len(rows), waitCount=len(wait), workBegin=first, workEnd=last,
                waitsPerSecond=len(wait) * _HZ / (last - first), targetsPerSecond=len(rows) * _HZ / (last - first),
                atOrAfterRelease=after_release, atOrAfterLeave=after_leave,
                wait=_percentiles(wait, _HZ), fromLeave=_percentiles(returns, _HZ), **phases)


def read_handle_bench(payload, bits, kind, nonce):
    _require(type(payload) is bytes and 0 < len(payload) <= 2_097_152 and payload.endswith(b"\n"),
             "truncated or oversized handle log")
    _require(type(bits) is int and bits in (32, 64) and kind in ("thread", "process")
             and type(nonce) is str and re.fullmatch("[a-f0-9]{16}", nonce), "invalid handle request")
    rounds, warmup = (512, 8) if kind == "thread" else (16, 1)
    lines = payload.splitlines()
    _require(len(lines) == 3 * rounds + 3, "incomplete handle log")
    rows = [json.loads(line, object_pairs_hook=_fields) for line in lines]
    _require(all(type(row) is dict for row in rows), "invalid handle row")
    ready, done = rows[:2]
    _check(ready, dict(type="batch-ready", kind=kind, bits=bits, frequency=_HZ, nonce=nonce,
                       rounds=rounds, warmup=warmup, threads=8))
    begin, end = done.get("begin"), done.get("end")
    _require(_positive(begin) and _positive(end) and begin < end, "invalid handle gate")
    _check(done, dict(type="batch-end", nonce=nonce, begin=begin, end=end))
    _check(rows[-1], dict(joined=8, targets=rounds * 3, waits=rounds * 14, ticket=warmup + rounds * 3))
    previous = begin
    workers = {}
    targets = set()
    phases = []
    for j, n in enumerate((2, 4, 8)):
        group = rows[2 + j * rounds:2 + (j + 1) * rounds]
        for index, row in enumerate(group):
            target, ticks, samples = (row.get(k) for k in ("id", "ticks", "waiters"))
            _check(row, dict(n=n, round=index, id=target, ticks=ticks, waiters=samples))
            _require(_positive(target) and target < 1 << 32, "invalid target id")
            targets.add(target)
            _require(type(ticks) is list and len(ticks) == 8 and all(_positive(x) for x in ticks)
                     and ticks == sorted(ticks) and previous <= ticks[0] < ticks[-1] <= end, "invalid target clock")
            previous = ticks[-1]
            _require(type(samples) is list and len(samples) == n, "missing handle waiter")
            for i, sample in enumerate(samples):
                _require(type(sample) is list and len(sample) == 3 and all(_positive(x) for x in sample),
                         "invalid waiter sample")
                tid, start, stop = sample
                _require(tid < 1 << 32 and workers.setdefault(i, tid) == tid, "changed worker")
                _require(ticks[3] <= start <= stop <= ticks[6] and ticks[5] <= stop, "invalid wait clock")
        phases.append(_summarize(group))
    _require(len(set(workers.values())) == 8 and (kind == "process" or targets.isdisjoint(workers.values())),
             "reused live worker id")
    first, last = phases[0]["workBegin"], phases[-1]["workEnd"]
    return dict(ready=ready, done=done, workers=list(workers.values()), summary=phases, workBegin=first,
                workEnd=last, workNS=(last - first) * 100, waitCount=14 * rounds,
                waitsPerSecond=14 * rounds * _HZ / (last - first))
