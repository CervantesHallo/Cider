import json
import re


_CASES = 6
_TRIALS = 12
_SIGNALED = 1
_TIMEOUT = 258
_FIELDS = {"round", "case", "manual", "initial", "before", "first", "after", "second",
           "terminal", "final", "begin", "end", "remaining"}


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _unique(items):
    row = dict(items)
    _require(len(items) == len(row), "duplicate timer field")
    return row


def read_timer_state(payload, bits, nonce):
    _require(type(payload) is bytes and 0 < len(payload) <= 131072 and payload.endswith(b"\n"),
             "incomplete or oversized timer state log")
    _require(type(bits) is int and bits in (32, 64) and type(nonce) is str and
             re.fullmatch("[0-9a-f]{16}", nonce), "invalid timer state request")
    lines = payload.splitlines()
    count = _CASES * _TRIALS * 2
    _require(len(lines) == count + 2, "wrong timer case count")
    rows = [json.loads(line, object_pairs_hook=_unique) for line in lines]
    _require(all(type(row) is dict for row in rows), "invalid record")
    header = dict(nonce=nonce, bits=bits, frequency=10000000, trials=_TRIALS, cases=_CASES)
    finish = dict(complete=count, nonce=nonce)
    for actual, expected in ((rows[0], header), (rows[-1], finish)):
        _require(actual == expected and all(type(actual[k]) is type(v) for k, v in expected.items()),
                 "timer state identity or completion mismatch")
    wait_errors, disagreements, margins = [], [], []
    previous = 0
    for index, row in enumerate(rows[1:-1]):
        _require(row.keys() == _FIELDS and all(type(v) is int for v in row.values()), "invalid timer fields")
        trial, offset = divmod(index, _CASES * 2)
        case = (trial + offset // 2) % _CASES
        manual = (trial + offset) % 2
        _require((row["round"], row["case"], row["manual"]) == (trial, case, manual),
                 "timer order or type changed")
        _require(row["initial"] == int(case != 0), "initial timer state unconfirmed")
        begin, end = row["begin"], row["end"]
        _require(0 < begin <= end < 1 << 63 and previous <= begin and end - begin < 100000000,
                 "invalid timer observation window")
        previous = end
        if case in (0, 3, 4, 5):
            _require(end - begin < row["remaining"] <= 600000000, "deadline overlaps observation")
            if case != 0:
                margins.append(row["remaining"] - (end - begin))
        else:
            _require(row["remaining"] == 0, "nonzero remaining time after Wine timer expiry")
        expected_first = _SIGNALED if case in (1, 2) else _TIMEOUT
        expected_next = expected_first if manual else _TIMEOUT
        for query, wait, expected in (("before", "first", expected_first),
                                      ("after", "second", expected_next),
                                      ("terminal", "final", expected_next)):
            value = row[wait]
            _require(value in (_SIGNALED, _TIMEOUT) and row[query] in (0, 1), "unexpected wait or state")
            if value != expected:
                wait_errors.append((trial, case, manual, wait, expected, value))
            if row[query] != int(value == _SIGNALED):
                disagreements.append((trial, case, manual, query, row[query], value))
    return dict(observations=count, minRearmMargin100ns=min(margins),
                waitErrors=wait_errors, queryDifferences=disagreements)


def read_timer_query(payload, bits, nonce):
    _require(type(payload) is bytes and 0 < len(payload) <= 131072 and payload.endswith(b"\n"),
             "incomplete or oversized timer query log")
    _require(type(bits) is int and bits in (32, 64) and type(nonce) is str and
             re.fullmatch("[0-9a-f]{16}", nonce), "invalid timer query request")
    lines = payload.splitlines()
    _require(len(lines) == 132, "wrong timer query count")
    rows = [json.loads(line, object_pairs_hook=_unique) for line in lines]
    _require(all(type(row) is dict for row in rows), "invalid query record")
    _require(rows[0] == dict(nonce=nonce, bits=bits, rounds=64) and
             type(rows[0]["bits"]) is int and type(rows[0]["rounds"]) is int and
             rows[-1] == dict(complete=True, nonce=nonce) and rows[-1]["complete"] is True,
             "timer query identity or completion mismatch")
    errors = []
    observed = []
    for manual in (0, 1):
        offset = 1 + 65 * manual
        block = rows[offset:offset + 64]
        end = rows[offset + 64]
        _require(all(type(v) is int for v in end.values()) and 0 < end.get("tid", 0) < 2**32 and
                 end == dict(manual=manual, joined=64, tid=end["tid"], denied=0xc0000022),
                 "timer query access or join mismatch")
        for i, row in enumerate(block):
            _require(set(row) == {"manual", "round", "racing", "after", "poll", "cancel"} and
                     all(type(v) is int for v in row.values()) and row["round"] == i and
                     row["manual"] == manual and row["poll"] == (0 if manual else _TIMEOUT) and
                     all(row[k] in (0, 1) for k in ("racing", "after", "cancel")),
                     "invalid timer query iteration")
            for field in ("racing", "after", "cancel"):
                if not manual and field == "racing":
                    continue
                if row[field] != manual:
                    errors.append((manual, i, field, row[field]))
        observed.append(sum(r["racing"] for r in block))
    return dict(handoffs=128, racingSignaled=observed, queryDifferences=errors)
