import json
import unittest

from iocp_bench_validation import read_iocp_bench
from paired_bench_validation import read_pipe_bench


NONCE = "1234567890abcdef"


def log_rows(bits, threads):
    origin = 45_000_000_000_000
    yield dict(type="batch-ready", bits=bits, nonce=NONCE, threads=threads,
               warmup=256, rounds=4096, frequency=10_000_000)
    yield dict(type="batch-end", nonce=NONCE, begin=origin, end=origin + 82000)
    for i in range(threads):
        yield dict(type="worker", index=i, tid=100 + i, sent=4352, received=4352,
                   first=origin + 1, last=origin + 81921)
    for lane in range(threads // 2):
        for base in range(0, 4096, 16):
            values = []
            for j in range(base, base + 16):
                a = origin + 10 + 20 * j
                values.append([a, a + 2, a + 3, a + 9])
            yield dict(type="ticks", pair=lane, index=base, values=values)
    yield dict(type="complete", packets=4096 * threads, joined=threads, empty=threads)


def encode(rows):
    return b"".join(json.dumps(row, separators=(",", ":")).encode() + b"\r\n" for row in rows)


def pipe_rows(bits, threads):
    for row in log_rows(bits, threads):
        if row["type"] == "batch-ready":
            row.update(workload="pipe", bytes=64, waitIndex=2)
        elif row["type"] == "worker":
            row.update(pendingReads=4352, pendingWrites=4352 if row["index"] % 2 else 0, controls=2)
        yield row


class PipeBenchmark(unittest.TestCase):
    def test_transports_and_widths(self):
        for bits in (32, 64):
            for threads in (2, 4, 8):
                raw = encode(pipe_rows(bits, threads))
                r = read_pipe_bench(raw, bits, threads, NONCE)
                self.assertEqual(r["packetCount"], 4096 * threads)
                self.assertEqual(r["packet"]["p99_ns"], 600)
                self.assertEqual(r["workNS"], 8_192_000)
                with self.assertRaises(ValueError):
                    read_iocp_bench(raw, bits, threads, NONCE)
                with self.assertRaises(ValueError):
                    read_pipe_bench(encode(log_rows(bits, threads)), bits, threads, NONCE)

    def test_first_read_is_armed_before_first_request(self):
        rows = list(pipe_rows(64, 2))
        rows[3]["first"] = rows[4]["values"][0][0] + 1
        with self.assertRaisesRegex(ValueError, "request before reader start"):
            read_pipe_bench(encode(rows), 64, 2, NONCE)
        rows = list(log_rows(64, 2))
        rows[3]["first"] = rows[4]["values"][0][0] + 1
        read_iocp_bench(encode(rows), 64, 2, NONCE)

    def test_completion_only_is_explicit(self):
        rows = list(pipe_rows(32, 4))
        with self.assertRaises(ValueError):
            read_pipe_bench(encode(rows), 32, 4, NONCE, completion_only=True)
        rows[0]["waitIndex"] = 0
        read_pipe_bench(encode(rows), 32, 4, NONCE, completion_only=True)
        for wrong in (False, 1, None):
            with self.assertRaises(ValueError):
                read_pipe_bench(encode(rows), 32, 4, NONCE, completion_only=wrong)

    def test_reply_before_reader_finish(self):
        for single in (True, False):
            rows = list(pipe_rows(64, 2))
            rows[0]["waitIndex"] = 0 if single else 2
            rows[3]["last"] = rows[-2]["values"][-1][2] - 1
            with self.assertRaisesRegex(ValueError, "out-of-order packet clock"):
                read_pipe_bench(encode(rows), 64, 2, NONCE, completion_only=single)

    def test_pipe_contract(self):
        for index, field, value in [(0, "workload", "iocp"), (0, "waitIndex", 1), (0, "bytes", 63),
                                    (2, "pendingReads", 4351), (3, "controls", 1), (3, "pendingWrites", True),
                                    (3, "pendingWrites", 4353), (2, "pendingWrites", -1)]:
            rows = list(pipe_rows(32, 2))
            rows[index][field] = value
            with self.assertRaises(ValueError):
                read_pipe_bench(encode(rows), 32, 2, NONCE)


class IoCompletionBenchmark(unittest.TestCase):
    def test_all_widths(self):
        for bits in (32, 64):
            for threads in (2, 4, 8):
                raw = encode(log_rows(bits, threads))
                r = read_iocp_bench(raw, bits, threads, NONCE)
                self.assertEqual(r["packetCount"], 4096 * threads)
                self.assertEqual(r["workNS"], 8_192_000)
                self.assertEqual(r["packetsPerSecond"], 500_000 * threads)
                self.assertEqual(r["request"]["p50_ns"], 200)
                self.assertEqual(r["packet"]["p50_ns"], 200)
                self.assertEqual(r["packet"]["p99_ns"], 600)
                self.assertEqual(r["roundtrip"]["p99_9_ns"], 900)
                self.assertEqual(len(r["perPair"]), threads // 2)

    def test_incomplete_and_wrong_identity(self):
        raw = encode(log_rows(32, 2))
        for args in [(raw, 64, 2, NONCE), (raw, 32, 4, NONCE), (raw, 32, 2, "e" * 16),
                     (raw[:-2], 32, 2, NONCE), (raw + raw, 32, 2, NONCE),
                     (raw.replace(b'"pair":0', b'"pair":0,"pair":0', 1), 32, 2, NONCE)]:
            with self.assertRaises(ValueError):
                read_iocp_bench(*args)

    def test_clock_progress_per_direction_and_lane(self):
        rows = list(log_rows(64, 4))
        blocks = [row for row in rows if row["type"] == "ticks" and row["pair"] == 1]
        first = blocks[0]["values"][0]
        first[1] = first[0]
        first[3] = first[2]
        read_iocp_bench(encode(rows), 64, 4, NONCE)
        for index in (1, 3):
            for block in blocks:
                for ticks in block["values"]:
                    ticks[index] = ticks[index - 1]
            with self.assertRaisesRegex(ValueError, "no clock progress"):
                read_iocp_bench(encode(rows), 64, 4, NONCE)
            for block in blocks:
                for ticks in block["values"]:
                    ticks[index] = ticks[index - 1] + 1
        for block in blocks:
            block["values"] = [[first[0]] * 4 for _ in range(16)]
        with self.assertRaisesRegex(ValueError, "no clock progress"):
            read_iocp_bench(encode(rows), 64, 4, NONCE)

    def test_corrupt_measurements(self):
        for index, key, value in [(0, "frequency", True), (1, "end", 1), (2, "index", False),
                                  (3, "tid", 100), (3, "sent", 4096), (4, "values", []),
                                  (4, "pair", 1), (5, "index", 0), (-1, "packets", 4096),
                                  (-1, "joined", 1), (-1, "empty", 0)]:
            rows = list(log_rows(64, 2))
            rows[index][key] = value
            with self.assertRaises(ValueError):
                read_iocp_bench(encode(rows), 64, 2, NONCE)
        for change in (0, 1, 2, 3):
            rows = list(log_rows(64, 2))
            sample = rows[4]["values"][1]
            if change == 0:
                sample[0] = rows[4]["values"][0][0]
            elif change == 1:
                sample[1] = sample[0] - 1
            elif change == 2:
                sample[2] = sample[3] + 1
            else:
                sample[3] = float(sample[3])
            with self.assertRaises(ValueError):
                read_iocp_bench(encode(rows), 64, 2, NONCE)


if __name__ == "__main__":
    unittest.main()
