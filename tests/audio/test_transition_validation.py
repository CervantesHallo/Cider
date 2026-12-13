import json
import unittest

from transition_validation import read_transition


NONCE = "1234567890abcdef"


def example():
    rows = []
    times = []
    for i, mask in enumerate((0, 3, 1, 2, 2, 1, 3, 0)):
        start = 2000000+i*15000000
        times.append(dict(mask=mask, frames=36 if mask & 2 else 0,
                          times=[start+x for x in [0, 3000000, 3000000, 9000000, 14000000]]))
    for i in range(1230):
        t = 1000 + i*100000
        a = i*1600 % 705600
        b = i*400 % 176400
        rows.append([t, t+25, t+50, a, b, a, b])
    return [dict(type="transition", bits=32, nonce=NONCE, hz=10000000, count=len(rows)),
            *times, *rows, dict(type="complete", loops=2, effects=4, frames=144, joined=True)]


def parse(data):
    return read_transition(b"".join(json.dumps(t).encode()+b"\r\n" for t in data), NONCE)


class Tests(unittest.TestCase):
    def test_nominal_and_wrap(self):
        result = parse(example())
        self.assertEqual(result["total"]["channels"][0], dict(steps=1229, bytes=1966400, ambiguousSteps=0))
        self.assertEqual(result["total"]["denseJoint40ms"], 0)

    def test_together_only(self):
        data = example()
        for i in range(70, 77):
            data[i][3:5] = data[69][3:5]
        found = parse(data)
        self.assertEqual(found["phases"][0]["active"]["denseJoint40ms"], 1)
        self.assertEqual(found["total"]["denseJoint40ms"], 1)
        data[73][4] += 2
        self.assertEqual(parse(data)["total"]["denseJoint40ms"], 0)

    def test_reject(self):
        for i, field, value in [(0, "nonce", "0"*16), (0, "bits", 32.0), (0, "hz", 10000000.0),
                                (1, "mask", False), (1, "frames", False), (2, "frames", 0), (-1, "loops", 2.0),
                                (11, 0, 1), (20, 3, 705600), (25, 6, 3), (-1, "joined", 1)]:
            records = example()
            records[i][field] = value
            with self.subTest(i=i, field=field), self.assertRaises(ValueError):
                parse(records)
