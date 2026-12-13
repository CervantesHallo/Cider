import json
import unittest

from wait_clock_validation import read_clock


NONCE = "a024689abcdef135" * 2


def encode(rows):
    return b"".join(json.dumps(x, separators=(",", ":")).encode() + b"\r\n" for x in rows)


def contract(bits):
    yield dict(type="verify", bits=bits, frequency=10000000, nonce=NONCE)
    for mode in (0, 1):
        now = 1000 + mode * 20000000
        wall = 135000000000000000
        for i, delta in enumerate((0, -10000, -156000, -1000000, 10000, 156000, 1000000)):
            due = wall + delta if delta > 0 else delta
            yield dict(mode=mode, timeout=i, deadline=due, before=now, after=now + abs(delta), status=258)
            now += abs(delta) + 1
        for i, due in enumerate((0, 1, -30000000, wall + 30000000, (1 << 63) - 1, 0)):
            yield dict(mode=mode, ready=i, deadline=due, before=now, after=now+90, status=mode)
            now += 100
    yield dict(joined=8, timeout=14, ready=12)


def benchmark(bits):
    yield dict(type="bench", bits=bits, frequency=10000000, nonce=NONCE)
    for i in range(4):
        yield dict(edge=i, nonce=NONCE, stamp=30000000 * i + 1000)
    for n, g in zip((2, 4, 8), range(3)):
        for k in range(8):
            now = 30000000 * g + k * 50000 + 14000000
            yield dict(n=n, shape=k, begin=now, end=now + 30000)
            for i in range(n):
                yield dict(tid=67+i, first=now+50+i, last=now+20000, ticks=[10+i] * 1024)
    yield dict(joined=8, waits=114688, warmup=4096)


class ClockTests(unittest.TestCase):
    def test_contract(self):
        for bits in (32, 64):
            row = read_clock(encode(contract(bits)), bits, "verify", NONCE)
            self.assertEqual(row["timeoutTicks"], [0, 10000, 156000, 1000000, 10000, 156000, 1000000] * 2)
            self.assertEqual(row["ready"], 12)

    def test_reject_timeouts(self):
        for index, key, value in [(0, "bits", 64), (1, "timeout", False), (2, "deadline", 0),
                                  (5, "deadline", 9), (9, "deadline", -1), (12, "deadline", 0),
                                  (19, "after", 1), (22, "status", 0), (-1, "joined", 7)]:
            rows = list(contract(32))
            rows[index][key] = value
            with self.subTest(index=index, key=key), self.assertRaises(ValueError):
                read_clock(encode(rows), 32, "verify", NONCE)

    def test_samples(self):
        result = read_clock(encode(benchmark(64)), 64, "bench", NONCE)
        self.assertEqual(result["waits"], 114688)
        self.assertEqual(result["workers"], list(range(67, 75)))
        self.assertEqual(result["phases"][1]["measures"][5]["count"], 4096)
        self.assertEqual(result["phases"][2]["measures"][3]["p50_ns"], 1300)
        self.assertEqual(result["phases"][2]["measures"][4]["p99_9_ns"], 1700)
        self.assertEqual(result["phases"][0]["measures"][0]["overlapNS"], 1994900)

    def test_reject_worker_and_order(self):
        for index, key, value in [(0, "frequency", 1), (2, "stamp", 500), (5, "shape", 1), (5, "begin", 1),
                                  (6, "first", 10), (6, "ticks", [0] * 1024), (7, "ticks", [True] * 1024),
                                  (7, "tid", 67), (9, "tid", 85), (9, "ticks", [1000] * 1024), (-1, "waits", 0)]:
            rows = list(benchmark(32))
            rows[index][key] = value
            with self.subTest(index=index, key=key), self.assertRaises(ValueError):
                read_clock(encode(rows), 32, "bench", NONCE)

    def test_bad_envelope(self):
        data = encode(contract(64))
        for payload in (data[:-1], data+b"\n", data.replace(b'"bits":64', b'"bits":64,"bits":64', 1)):
            with self.assertRaises(ValueError):
                read_clock(payload, 64, "verify", NONCE)
