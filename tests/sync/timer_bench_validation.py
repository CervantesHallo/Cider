import json
import re

from paired_bench_validation import _check, _fields, _positive, _require


_ROUNDS = 2048
_DUE = 10000
_BLOCK = 16


def _distribution(values):
    ordered = sorted(values)

    def at(rank):
        return 100 * ordered[(rank * len(ordered) - 1) // 1000]

    return dict(count=len(ordered), min_ns=100 * ordered[0], p50_ns=at(500),
                p99_ns=at(990), p99_9_ns=at(999), max_ns=at(1000))


def _stats(rows):
    return dict(arm=_distribution(b - a for a, b, c, d in rows),
                wait=_distribution(d - c for a, b, c, d in rows),
                total=_distribution(d - a for a, b, c, d in rows),
                fromArmStart=_distribution(d - a - _DUE for a, b, c, d in rows),
                fromArmReturn=_distribution(d - b - _DUE for a, b, c, d in rows),
                beforeStartDeadline=sum(d < a + _DUE for a, b, c, d in rows),
                beforeReturnDeadline=sum(d < b + _DUE for a, b, c, d in rows),
                waitAfterStartDeadline=sum(c >= a + _DUE for a, b, c, d in rows))


def read_timer_bench(payload, bits, threads, nonce):
    _require(type(payload) is bytes and 0 < len(payload) <= 2_097_152 and payload.endswith(b"\n"),
             "truncated or oversized timer log")
    _require(type(bits) is int and bits in (32, 64) and type(threads) is int and threads in (2, 4, 8)
             and type(nonce) is str and re.fullmatch("[a-f0-9]{16}", nonce), "invalid timer request")
    lines = payload.splitlines()
    _require(len(lines) == 3 + threads + threads * (_ROUNDS // _BLOCK), "incomplete timer log")
    rows = [json.loads(line, object_pairs_hook=_fields) for line in lines]
    _require(all(type(row) is dict for row in rows), "invalid timer record")
    ready, done = rows[:2]
    _check(ready, dict(type="batch-ready", workload="timer", nonce=nonce, bits=bits, threads=threads,
                       frequency=10_000_000, due100ns=_DUE, rounds=_ROUNDS, warmup=64))
    begin, end = done.get("begin"), done.get("end")
    _require(_positive(begin) and _positive(end) and begin < end, "invalid timer gate")
    _check(done, dict(type="batch-end", nonce=nonce, begin=begin, end=end))
    waits = threads * _ROUNDS
    _check(rows[-1], dict(type="complete", joined=threads, waits=waits))
    workers = rows[2:2 + threads]
    cursor = 2 + threads
    groups = [[], []]
    for i, worker in enumerate(workers):
        tid, first, last = (worker.get(key) for key in ("tid", "first", "last"))
        _require(_positive(tid) and tid < 1 << 32 and _positive(first) and _positive(last)
                 and begin <= first < last <= end, "worker outside timer gate")
        _check(worker, dict(type="worker", index=i, tid=tid, first=first, last=last,
                            auto=_ROUNDS // 2, manual=_ROUNDS // 2, controls=4))
        previous = first
        for base in range(0, _ROUNDS, _BLOCK):
            block = rows[cursor]
            cursor += 1
            values = block.get("values")
            _require(type(values) is list and len(values) == _BLOCK, "wrong timer block")
            _check(block, dict(type="ticks", worker=i, base=base, values=values))
            for offset, sample in enumerate(values):
                _require(type(sample) is list and len(sample) == 4 and all(_positive(t) for t in sample),
                         "malformed timer sample")
                a, b, c, d = sample
                _require(previous <= a <= b <= c <= d <= last and a < d, "invalid timer clock order")
                groups[(i + base + offset) % 2].append(sample)
                previous = d
    _require(len({w["tid"] for w in workers}) == threads, "duplicate timer worker")
    _require(cursor == len(rows) - 1 and all(len(q) == waits // 2 for q in groups), "wrong timer totals")
    lo = min(w["first"] for w in workers)
    hi = max(w["last"] for w in workers)
    return dict(ready=ready, done=done, workers=workers, workBegin=lo, workEnd=hi,
                workNS=(hi - lo) * 100, waitCount=waits, waitsPerSecond=waits * 10_000_000 / (hi - lo),
                auto=_stats(groups[0]), manual=_stats(groups[1]), combined=_stats(groups[0] + groups[1]))
