import json
import unittest

from timer_state_validation import read_timer_query, read_timer_state


NONCE = "0011223344556677"


def fixture():
    yield dict(nonce=NONCE, bits=64, frequency=10000000, trials=12, cases=6)
    for i in range(12):
        for j in range(6):
            for k in range(2):
                case, manual = (i + j) % 6, (i + k) % 2
                due = case in (1, 2)
                begin = 100000 + 10000 * (12 * i + 2 * j + k)
                yield {"round": i, "case": case, "manual": manual, "initial": int(case != 0),
                       "before": int(due), "first": 1 if due else 258, "after": int(due and manual),
                       "second": 1 if due and manual else 258, "terminal": int(due and manual),
                       "final": 1 if due and manual else 258, "begin": begin, "end": begin + 100,
                       "remaining": 0 if due else 599999500}
    yield dict(complete=144, nonce=NONCE)


def encode(rows):
    return b"".join(json.dumps(r).encode() + b"\r\n" for r in rows)


class TimerState(unittest.TestCase):
    def test_cancel_and_rearm(self):
        result = read_timer_state(encode(fixture()), 64, NONCE)
        self.assertEqual(result, dict(observations=144, minRearmMargin100ns=599999400,
                                      waitErrors=[], queryDifferences=[]))

    def test_separate_wait_and_query(self):
        rows = list(fixture())
        rows[7].update(before=1, first=1)
        rows[3].update(after=1)
        result = read_timer_state(encode(rows), 64, NONCE)
        self.assertEqual(result["waitErrors"], [(0, 3, 0, "first", 258, 1)])
        self.assertEqual(result["queryDifferences"], [(0, 1, 0, "after", 1, 258)])

    def test_invalid_evidence(self):
        for index, k, value in [(0, "bits", 32), (1, "before", True), (3, "first", 0),
                                (3, "remaining", -1), (4, "remaining", 600000000),
                                (5, "initial", 0), (5, "remaining", 1), (6, "round", 1), (7, "remaining", 100),
                                (8, "remaining", 600000001), (9, "begin", 1), (10, "end", 1),
                                (-1, "complete", 144.0)]:
            rows = list(fixture())
            rows[index][k] = value
            with self.assertRaises(ValueError):
                read_timer_state(encode(rows), 64, NONCE)
        raw = encode(fixture())
        for invalid in (raw[:-2], raw + raw, raw.replace(b'"case": 0', b'"case": 0, "case": 0', 1)):
            with self.assertRaises(ValueError):
                read_timer_state(invalid, 64, NONCE)


def query_rows():
    yield dict(nonce=NONCE, bits=32, rounds=64)
    for m in (0, 1):
        for i in range(64):
            yield dict(manual=m, round=i, racing=1 if m else i % 2, after=m,
                       cancel=m, poll=0 if m else 258)
        yield dict(manual=m, joined=64, tid=101 + m, denied=0xc0000022)
    yield dict(complete=True, nonce=NONCE)


class TimerQuery(unittest.TestCase):
    def test_query_boundaries(self):
        rows = list(query_rows())
        self.assertEqual(read_timer_query(encode(rows), 32, NONCE),
                         dict(handoffs=128, racingSignaled=[32, 64], queryDifferences=[]))
        rows[1].update(after=1, cancel=1)
        rows[66].update(racing=0)
        report = read_timer_query(encode(rows), 32, NONCE)
        self.assertEqual(report["queryDifferences"],
                         [(0, 0, "after", 1), (0, 0, "cancel", 1), (1, 0, "racing", 0)])

    def test_query_corruptions(self):
        for index, field, value in [(0, "bits", 32.0), (1, "racing", 2), (2, "after", True),
                                    (3, "round", 1), (4, "manual", 1), (5, "poll", 0),
                                    (65, "tid", 0), (66, "poll", 258), (130, "joined", 63),
                                    (130, "denied", 0), (-1, "complete", 1)]:
            rows = list(query_rows())
            rows[index][field] = value
            with self.assertRaises(ValueError):
                read_timer_query(encode(rows), 32, NONCE)
        raw = encode(query_rows())
        for bad in (raw[:-2], raw + raw, raw.replace(b'"poll": 0', b'"poll": 0, "poll": 0', 1)):
            with self.assertRaises(ValueError):
                read_timer_query(bad, 32, NONCE)


if __name__ == "__main__":
    unittest.main()
