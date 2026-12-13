import json
import re


_ROUNDS = 4096
_WARMUP = 256
_BLOCK = 16


def _require(ok, detail):
    if not ok:
        raise ValueError(detail)


def _fields(items):
    result = dict(items)
    _require(len(result) == len(items), "duplicate paired field")
    return result


def _check(record, expected):
    _require(type(record) is dict and record == expected and
             all(type(record[k]) is type(v) for k, v in expected.items()), "unexpected paired record")


def _positive(tick):
    return type(tick) is int and 0 < tick < 1 << 63


def _percentiles(values, frequency):
    ordered = sorted(values)

    def rank(thousandths):
        tick = ordered[(len(ordered) * thousandths - 1) // 1000]
        return tick * 1_000_000_000 / frequency

    return dict(count=len(values), p50_ns=rank(500), p99_ns=rank(990),
                p99_9_ns=rank(999), max_ns=rank(1000))


def read_iocp_bench(payload, bits, threads, nonce):
    return _read_bench(payload, bits, threads, nonce, False)


def read_pipe_bench(payload, bits, threads, nonce, *, completion_only=False):
    _require(type(completion_only) is bool, "invalid wait selection")
    return _read_bench(payload, bits, threads, nonce, True, completion_only)


def _read_bench(payload, bits, threads, nonce, pipe, completion_only=False):
    _require(type(payload) is bytes and 0 < len(payload) <= 2_097_152 and payload.endswith(b"\n"),
             "truncated or oversized paired log")
    _require(type(bits) is int and bits in (32, 64) and type(threads) is int and threads in (2, 4, 8)
             and type(nonce) is str and re.fullmatch("[a-f0-9]{16}", nonce), "invalid paired request")
    lanes = threads // 2
    lines = payload.splitlines()
    _require(len(lines) == 3 + threads + lanes * (_ROUNDS // _BLOCK), "incomplete paired log")
    rows = [json.loads(line, object_pairs_hook=_fields) for line in lines]
    _require(all(type(r) is dict for r in rows), "invalid paired row")
    ready, done = rows[:2]
    frequency = ready.get("frequency")
    _require(_positive(frequency), "invalid QPC frequency")
    header = dict(type="batch-ready", bits=bits, threads=threads, nonce=nonce, frequency=frequency,
                  warmup=_WARMUP, rounds=_ROUNDS)
    if pipe:
        header.update(workload="pipe", bytes=64, waitIndex=0 if completion_only else 2)
    _check(ready, header)
    begin, end = done.get("begin"), done.get("end")
    _require(_positive(begin) and _positive(end) and begin < end, "invalid batch clock")
    _check(done, dict(type="batch-end", nonce=nonce, begin=begin, end=end))
    _check(rows[-1], dict(type="complete", joined=threads, empty=threads, packets=threads * _ROUNDS))
    workers = rows[2:2 + threads]
    for i, row in enumerate(workers):
        tid, first, last = row.get("tid"), row.get("first"), row.get("last")
        _require(_positive(tid) and tid < 1 << 32 and _positive(first) and _positive(last)
                 and begin <= first < last <= end, "worker outside gate")
        expected = dict(type="worker", index=i, tid=tid, first=first, last=last,
                        sent=_ROUNDS + _WARMUP, received=_ROUNDS + _WARMUP)
        if pipe:
            pending = row.get("pendingWrites")
            _require(type(pending) is int and 0 <= pending <= expected["sent"], "invalid write count")
            expected.update(pendingReads=expected["received"], pendingWrites=pending, controls=2)
        _check(row, expected)
    _require(len({w["tid"] for w in workers}) == threads, "worker TID reused")
    requests, replies, roundtrips = [], [], []
    cursor = 2 + threads
    per_pair = []
    for lane in range(lanes):
        source, peer = workers[2 * lane:2 * lane + 2]
        previous = source["first"]
        for index in range(0, _ROUNDS, _BLOCK):
            block = rows[cursor]
            cursor += 1
            values = block.get("values")
            _require(type(values) is list and len(values) == _BLOCK, "invalid paired block size")
            _check(block, dict(type="ticks", pair=lane, index=index, values=values))
            for row in values:
                _require(type(row) is list and len(row) == 4 and all(_positive(t) for t in row),
                         "invalid packet clock")
                a, b, c, d = row
                _require(previous <= a <= b <= c <= d <= source["last"] and
                         peer["first"] <= b <= c <= peer["last"], "out-of-order packet clock")
                _require(not pipe or peer["first"] <= a, "request before reader start")
                requests.append(b - a)
                replies.append(d - c)
                roundtrips.append(d - a)
                previous = d
        _require(any(requests[-_ROUNDS:]) and any(replies[-_ROUNDS:]), "no clock progress in paired direction")
        per_pair.append(dict(pair=lane, request=_percentiles(requests[-_ROUNDS:], frequency),
                             reply=_percentiles(replies[-_ROUNDS:], frequency),
                             roundtrip=_percentiles(roundtrips[-_ROUNDS:], frequency)))
    work_begin = min(w["first"] for w in workers)
    work_end = max(w["last"] for w in workers)
    packets = len(requests) + len(replies)
    _require(cursor == len(rows) - 1 and packets == threads * _ROUNDS, "wrong packet count")
    return dict(ready=ready, done=done, workers=workers, perPair=per_pair,
                workBegin=work_begin, workEnd=work_end, packetCount=packets,
                workNS=(work_end - work_begin) * 1_000_000_000 / frequency,
                packetsPerSecond=packets * frequency / (work_end - work_begin),
                packet=_percentiles(requests + replies, frequency),
                request=_percentiles(requests, frequency), reply=_percentiles(replies, frequency),
                roundtrip=_percentiles(roundtrips, frequency))
