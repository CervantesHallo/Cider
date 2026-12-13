import json
import unittest

from timer_bench_validation import read_timer_bench


NONCE = "a123b456c789d012"


def log_rows(bits, threads):
    origin = 33_333_333_333_333
    yield dict(type="batch-ready", workload="timer", nonce=NONCE, bits=bits, threads=threads,
               frequency=10_000_000, due100ns=10_000, rounds=2048, warmup=64)
    yield dict(type="batch-end", nonce=NONCE, begin=origin - 1, end=origin + 2048 * 15000 + threads)
    for i in range(threads):
        yield dict(type="worker", index=i, tid=400 + i, first=origin + i, last=origin + i + 2048 * 15000,
                   auto=1024, manual=1024, controls=4)
    for i in range(threads):
        for base in range(0, 2048, 16):
            values = []
            for j in range(base, base + 16):
                a = origin + 15000 * j + i
                d = a + (11000 if (i + j) % 2 else 9900)
                values.append([a, a + 50, a + 51, d])
            yield dict(type="ticks", worker=i, base=base, values=values)
    yield dict(type="complete", joined=threads, waits=threads * 2048)


def encode(rows):
    return b"".join(json.dumps(row, separators=(",", ":")).encode() + b"\r\n" for row in rows)


class TimerBench(unittest.TestCase):
    def test_parity_and_deadlines(self):
        for bits in (32, 64):
            for threads in (2, 4, 8):
                r = read_timer_bench(encode(log_rows(bits, threads)), bits, threads, NONCE)
                self.assertEqual(r["waitCount"], threads * 2048)
                self.assertEqual(r["workNS"], (2048 * 15000 + threads - 1) * 100)
                self.assertEqual(r["combined"]["arm"]["p50_ns"], 5000)
                self.assertEqual(r["combined"]["wait"]["p99_ns"], 1094900)
                self.assertEqual(r["combined"]["fromArmStart"]["p50_ns"], -10000)
                self.assertEqual(r["auto"]["fromArmReturn"]["p99_9_ns"], -15000)
                self.assertEqual(r["manual"]["fromArmStart"]["min_ns"], 100000)
                self.assertEqual(r["combined"]["beforeStartDeadline"], threads * 1024)

    def test_retains_boundary_samples(self):
        rows = list(log_rows(64, 2))
        a = rows[4]["values"][0][0]
        rows[4]["values"][0] = [a, a + 10000, a + 10001, a + 10002]
        r = read_timer_bench(encode(rows), 64, 2, NONCE)
        self.assertEqual(r["auto"]["waitAfterStartDeadline"], 1)
        self.assertEqual(r["auto"]["beforeStartDeadline"], 2047)
        self.assertEqual(r["auto"]["beforeReturnDeadline"], 2048)
        self.assertEqual(r["auto"]["fromArmStart"]["max_ns"], 200)

    def test_rejects_invalid_logs(self):
        raw = encode(log_rows(32, 2))
        for bad in (raw[:-4], raw + raw, raw + b"\n", raw.replace(b'"base":0', b'"base":0,"base":0', 1)):
            with self.assertRaises(ValueError):
                read_timer_bench(bad, 32, 2, NONCE)
        for i, key, val in [(0, "threads", 4), (0, "nonce", "0" * 16), (0, "frequency", 1), (0, "due100ns", True),
                            (0, "bits", 64), (1, "begin", False), (2, "auto", 1023), (2, "controls", 3),
                            (3, "tid", 400), (4, "worker", 1), (5, "base", 0), (6, "values", []),
                            (-1, "joined", 1), (-1, "waits", 1)]:
            rows = list(log_rows(32, 2))
            rows[i][key] = val
            with self.assertRaises(ValueError):
                read_timer_bench(encode(rows), 32, 2, NONCE)
        for offset, value in [(0, 1), (1, True), (2, 1), (3, 1), (3, 1 << 63)]:
            rows = list(log_rows(32, 2))
            rows[4]["values"][1][offset] = value
            with self.assertRaises(ValueError):
                read_timer_bench(encode(rows), 32, 2, NONCE)


if __name__ == "__main__":
    unittest.main()
