import json
import re


def _check(condition, message):
    if not condition:
        raise ValueError(message)


def _unique(pairs):
    data = dict(pairs)
    _check(len(pairs) == len(data), "duplicate transition field")
    return data


def _quantiles(values):
    points = sorted(values)
    if not points:
        return None
    return {"median": points[(len(points)-1)//2], "p99": points[(99*len(points)-1)//100], "max": points[-1]}


def _section(rows, first, end):
    records = [p for p in rows if p[0] >= first and p[2] <= end]
    _check(len(records) >= 2, "missing position coverage")
    gaps = [b[0]-a[2] for a, b in zip(records, records[1:])]
    run = 0
    repeats = []
    for i in range(1, len(records)+1):
        if i == len(records) or records[i][3:5] != records[run][3:5]:
            if i-run > 1:
                length = records[i-1][0]-records[run][2]
                maximum = max(records[j+1][2]-records[j][0] for j in range(run, i-1))
                repeats.append((length, maximum))
            run = i
    moved = []
    for i, size in [(3, 705600), (4, 176400)]:
        delta = [(b[i]-a[i]) % size for a, b in zip(records, records[1:])]
        moved.append(dict(steps=sum(t > 0 for t in delta), bytes=sum(delta),
                          ambiguousSteps=sum(t >= size//2 for t in delta)))
    return dict(count=len(records), first=records[0][0], last=records[-1][2], gaps=_quantiles(gaps),
                reads=_quantiles([v[2]-v[0] for v in records]), channels=moved,
                longestJointTicks=max((t for t, _ in repeats), default=0),
                denseJoint40ms=sum(t >= 400000 and step <= 200000 for t, step in repeats),
                sparseJoint40ms=sum(t >= 400000 and step > 200000 for t, step in repeats))


def read_transition(raw, nonce):
    _check(type(raw) is bytes and 0 < len(raw) <= 4*1024**2 and raw.endswith(b"\n"), "incomplete log")
    _check(type(nonce) is str and re.fullmatch("[0-9a-f]{16}", nonce), "invalid request")
    items = [json.loads(line, object_pairs_hook=_unique) for line in raw.splitlines()]
    header = items[0]
    _check(type(header) is dict and header == dict(type="transition", bits=32, nonce=nonce, hz=10000000,
                                                   count=len(items)-10), "request mismatch")
    _check(all(type(header[key]) is int for key in ("count", "bits", "hz")) and
           16 <= header["count"] <= 16384, "position count")
    _check(items[-1] == dict(type="complete", loops=2, effects=4, frames=144, joined=True)
           and items[-1]["joined"] is True and all(type(items[-1][key]) is int
           for key in ("loops", "effects", "frames")), "completion mismatch")
    rows = items[9:-1]
    previous = 0
    for p in rows:
        _check(type(p) is list and len(p) == 7 and all(type(i) is int and 0 <= i < 2**63 for i in p),
               "malformed cursor sample")
        _check(previous <= p[0] <= p[1] <= p[2] and p[0] > 0, "cursor clock reversed")
        _check(all(p[j] < size and p[j] % step == 0 for j, size, step in
                   [(3, 705600, 4), (4, 176400, 2), (5, 705600, 4), (6, 176400, 2)]), "invalid buffer position")
        previous = p[2]
    phases = []
    previous = rows[0][2]
    for i, mask in enumerate((0, 3, 1, 2, 2, 1, 3, 0)):
        stage = items[i+1]
        _check(type(stage) is dict and type(stage.get("mask")) is type(stage.get("frames")) is int and
               stage == dict(mask=mask, frames=36 if mask & 2 else 0, times=stage.get("times")), "phase mismatch")
        times = stage["times"]
        _check(type(times) is list and len(times) == 5 and
               all(type(t) is int and t > 0 for t in times), "phase clock missing")
        begin, trigger, playing, finish, stop = times
        _check(previous <= begin and begin+3000000 <= trigger <= playing and playing+6000000 <= finish
               and finish+5000000 <= stop <= rows[-1][0], "invalid exposure")
        phases.append(dict(mask=mask, times=times, effectCallTicks=playing-trigger,
                           lead=_section(rows, begin, trigger), active=_section(rows, trigger, finish),
                           recovery=_section(rows, finish, stop)))
        previous = stop
    total = _section(rows, rows[0][0], rows[-1][2])
    _check(all(v["steps"] > 0 for v in total["channels"]), "no observed playback")
    return dict(total=total, phases=phases)
