import json
import re

from paired_bench_validation import _check, _fields, _percentiles, _positive, _require


_NAMES = ("any2Empty", "all2Partial", "any8Last", "all8Ready", "any64Empty",
          "any2Relative", "any2Absolute", "any2Infinite")
_COUNT = 1024
_HZ = 10_000_000


def _validate_contract(rows):
    _require(len(rows) == 27, "clock case count")
    _check(rows[-1], dict(joined=8, timeout=14, ready=12))
    elapsed = []
    last = 0
    for idx, row in enumerate(rows[:-1]):
        mode, n = divmod(idx, 13)
        begin, end, limit = (row.get(k) for k in ("before", "after", "deadline"))
        _require(_positive(begin) and _positive(end) and last <= begin <= end and type(limit) is int,
                 "invalid clock case")
        last = end
        if n < 7:
            _check(row, dict(mode=mode, timeout=n, deadline=limit, before=begin, after=end, status=258))
            expected = (0, -10000, -156000, -1000000, None, None, None)[n]
            elapsed.append(end - begin)
        else:
            _check(row, dict(mode=mode, ready=n-7, deadline=limit, before=begin, after=end, status=mode))
            expected = (0, 1, -30000000, None, (1 << 63) - 1, 0)[n-7]
        if expected is None:
            _require(10**17 <= limit < (1 << 63) - 1, "invalid absolute deadline")
        else:
            _require(limit == expected, "changed deadline")
    return dict(timeoutTicks=elapsed, ready=12, joined=8)


def _validate_bench(rows, nonce):
    _require(len(rows) == 4 + len(_NAMES) * 17 + 1, "clock stream length")
    _check(rows[-1], dict(joined=8, waits=14 * _COUNT * len(_NAMES), warmup=8 * 64 * len(_NAMES)))
    edges = []
    for index, mark in enumerate(rows[:4]):
        stamp = mark.get("stamp")
        _require(_positive(stamp) and (not edges or edges[-1] < stamp), "invalid marker clock")
        _check(mark, dict(edge=index, nonce=nonce, stamp=stamp))
        edges.append(stamp)
    cursor = 4
    phases = []
    ids = {}
    for group, n in enumerate((2, 4, 8)):
        measures = []
        previous = edges[group]
        for idx, name in enumerate(_NAMES):
            item = rows[cursor]
            cursor += 1
            begin, end = item.get("begin"), item.get("end")
            _require(_positive(begin) and _positive(end) and previous <= begin < end <= edges[group + 1],
                     "invalid stage clock")
            _check(item, dict(n=n, shape=idx, begin=begin, end=end))
            previous = end
            spans = []
            samples = []
            for lane, row in enumerate(rows[cursor:cursor + n]):
                tid, first, last, ticks = (row.get(k) for k in ("tid", "first", "last", "ticks"))
                _require(_positive(tid) and tid < 1 << 32 and ids.setdefault(lane, tid) == tid, "worker changed")
                _require(_positive(first) and _positive(last) and begin <= first < last <= end,
                         "worker outside stage")
                _require(type(ticks) is list and len(ticks) == _COUNT and
                         all(type(t) is int and 0 <= t < 1 << 32 for t in ticks) and
                         0 < sum(ticks) <= last - first, "invalid clock distribution")
                _check(row, dict(tid=tid, first=first, last=last, ticks=ticks))
                spans.append((first, last))
                samples.extend(ticks)
            cursor += n
            lo = min(x[0] for x in spans)
            hi = max(x[1] for x in spans)
            overlap = max(0, min(x[1] for x in spans) - max(x[0] for x in spans))
            measures.append(dict(name=name, begin=begin, end=end, first=lo, last=hi,
                                 overlapNS=overlap * 100, rate=len(samples) * _HZ / (hi - lo),
                                 **_percentiles(samples, _HZ)))
        phases.append(dict(n=n, begin=measures[0]["begin"], end=measures[-1]["end"], measures=measures))
    _require(cursor == len(rows) - 1 and len(set(ids.values())) == 8, "duplicate worker")
    return dict(edges=edges, phases=phases, workers=list(ids.values()), waits=rows[-1]["waits"])


def read_clock(payload, bits, mode, nonce):
    _require(type(payload) is bytes and 0 < len(payload) <= 2_097_152 and payload.endswith(b"\n"),
             "clock log length")
    _require(type(bits) is int and bits in (32, 64) and mode in ("bench", "verify")
             and type(nonce) is str and re.fullmatch("[0-9a-f]{32}", nonce), "clock request")
    rows = [json.loads(line, object_pairs_hook=_fields) for line in payload.splitlines()]
    _require(bool(rows) and all(type(r) is dict for r in rows), "clock schema")
    _check(rows[0], dict(type=mode, bits=bits, frequency=_HZ, nonce=nonce))
    return _validate_contract(rows[1:]) if mode == "verify" else _validate_bench(rows[1:], nonce)
