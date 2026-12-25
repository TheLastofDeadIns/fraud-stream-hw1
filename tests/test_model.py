import csv
import io
import unittest

from app.preprocessing import features, unpack
from app.scorer import Scorer
from app.source import demo, from_csv


class ModelTest(unittest.TestCase):
    def setUp(self):
        self.row = demo(1)[0]["data"]

    def test_calendar_and_distance(self):
        row = dict(self.row, transaction_time="2020-06-07 02:15:00", lat=0, lon=0,
                   merchant_lat=0, merchant_lon=1)
        v = features(row)
        self.assertAlmostEqual(v["haversine"], 111.195, places=3)
        self.assertEqual((v["weekend"], v["hour"], v["minute"]), (1, 2, 15))
        self.assertNotIn("name_1", v)

    def test_bad_record(self):
        for row in [{}, dict(self.row, amount="NaN"), dict(self.row, lat=None)]:
            with self.assertRaises(ValueError):
                features(row)

    def test_csv_and_flat_message(self):
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=self.row)
        writer.writeheader()
        writer.writerow(self.row)
        record, = from_csv(buf.getvalue().encode("utf-8-sig"))
        self.assertEqual(unpack(record, "a")[1], unpack(self.row, "b")[1])
        self.assertEqual(unpack(self.row, "offset-1")[0], "offset-1")

    def test_cpu_inference(self):
        model = Scorer()
        self.assertEqual(set(model.names), set(features(self.row)))
        results = [model.predict(*unpack(row, "")) for row in demo(2)]
        self.assertEqual([r["fraud_flag"] for r in results], [1, 0])
        self.assertAlmostEqual(results[0]["score"], 0.94497438, places=6)
        for r in results:
            self.assertEqual(set(r), {"transaction_id", "score", "fraud_flag"})
            self.assertTrue(0 <= r["score"] <= 1)
