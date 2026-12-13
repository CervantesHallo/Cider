import json
import unittest

from handle_bench_validation import read_handle_bench


NONCE = "a0123456789bcdef"


def log_rows(bits, kind):
    rounds, warmup = (512, 8) if kind == "thread" else (16, 1)
    yield dict(type="batch-ready", kind=kind, bits=bits, frequency=10000000, nonce=NONCE,
               rounds=rounds, warmup=warmup, threads=8)
    yield dict(type="batch-end", nonce=NONCE, begin=99, end=100 + rounds * 300)
    for j, n in enumerate((2, 4, 8)):
        for k in range(rounds):
            t = 100 + (j * rounds + k) * 100
            yield dict(n=n, round=k, id=52, ticks=[t + x for x in (0, 4, 5, 10, 25, 30, 79, 80)],
                       waiters=[[i + 1, t + 11, t + 36 + i] for i in range(n)])
    yield dict(joined=8, targets=3 * rounds, waits=14 * rounds, ticket=warmup + 3 * rounds)


def encode(rows):
    return b"".join(json.dumps(row, separators=(",", ":")).encode() + b"\r\n" for row in rows)


class HandleBenchTests(unittest.TestCase):
    def test_phases(self):
        for bits, kind in ((32, "thread"), (64, "process")):
            result = read_handle_bench(encode(log_rows(bits, kind)), bits, kind, NONCE)
            self.assertEqual(result["waitCount"], 7168 if kind == "thread" else 224)
            self.assertEqual(result["workers"], list(range(1, 9)))
            for n, group in zip((2, 4, 8), result["summary"]):
                self.assertEqual(group["n"], n)
                self.assertEqual(group["fanout"]["p50_ns"], 100 * (n - 1))
                self.assertEqual(group["fromLeave"]["p99_9_ns"], 100 * (5 + n))
                self.assertEqual(group["fromLeave"]["count"], n * group["targets"])
                self.assertEqual(group["atOrAfterRelease"], 0)
                self.assertEqual(group["createdToEntry"]["p50_ns"], 100)
                self.assertEqual(group["lifetime"]["max_ns"], 8000)
                self.assertEqual(group["close"]["p99_ns"], 100)

    def read(self, rows):
        return read_handle_bench(encode(rows), 64, "process", NONCE)

    def test_late_included(self):
        rows = list(log_rows(64, "process"))
        rows[2]["waiters"][0][1] = 125
        rows[2]["waiters"][1][1] = 130
        phase = self.read(rows)["summary"][0]
        self.assertEqual((phase["atOrAfterRelease"], phase["atOrAfterLeave"], phase["waitCount"]), (2, 1, 32))

    def test_reject_bad_fields(self):
        for index, field, value in ((0, "warmup", True), (0, "nonce", "0" * 16), (0, "bits", 32),
                                    (1, "end", 101), (2, "id", 0), (2, "round", False), (2, "n", 4),
                                    (3, "ticks", list(range(110, 118))), (-1, "ticket", 48), (-1, "joined", 7)):
            rows = list(log_rows(64, "process"))
            rows[index][field] = value
            with self.subTest(index=index, field=field), self.assertRaises(ValueError):
                self.read(rows)

    def test_reject_bad_waiters(self):
        for sample in ([1, 109, 136], [1, 111, 129], [1, 111, 180], [1, 145, 136],
                       [2, 111, 136], [True, 111, 136], [1, 111], None):
            rows = list(log_rows(64, "process"))
            rows[2]["waiters"][0] = sample
            with self.assertRaises(ValueError):
                self.read(rows)
        rows = list(log_rows(32, "thread"))
        rows[2]["id"] = 8
        with self.assertRaises(ValueError):
            read_handle_bench(encode(rows), 32, "thread", NONCE)

    def test_reject_corrupt_log(self):
        data = encode(log_rows(64, "process"))
        for payload in (data[:-1], data + b"\n", data.replace(b'"id":52', b'"id":52,"id":52', 1)):
            with self.assertRaises(ValueError):
                read_handle_bench(payload, 64, "process", NONCE)
