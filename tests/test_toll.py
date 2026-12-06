import math
import unittest
from toll import charge, connect, distance_km, fare_paise, normalize_plate


class TollTests(unittest.TestCase):
    def setUp(self):
        self.db = connect()
        self.db.execute("INSERT INTO wallets VALUES (?,?)", ("DEMO", 10000))

    def tearDown(self):
        self.db.close()

    def test_distance(self):
        self.assertEqual(distance_km((0, 0), (0, 0)), 0)
        self.assertAlmostEqual(distance_km((0, 0), (0, 1)), 111.195, places=3)
        self.assertAlmostEqual(distance_km((0, 0), (0, 180)), math.pi*6371)
        self.assertAlmostEqual(distance_km((0, 179), (0, -179)), 222.390, places=3)

    def test_invalid_coordinates(self):
        for point in [(91, 0), (0, 181), (float("nan"), 0)]:
            with self.assertRaises(ValueError):
                distance_km(point, (0, 0))

    def test_fare(self):
        self.assertEqual(fare_paise("1.005", 1), 101)
        self.assertEqual(fare_paise(10, 3), 3000)
        for value in [-1, "NaN", "Infinity", "bad"]:
            with self.assertRaises(ValueError):
                fare_paise(value, 1)

    def test_approved_and_retry(self):
        result = charge(self.db, "e1", "DEMO", 8000)
        self.assertEqual(result["after_balance"], 2000)
        self.assertEqual(result, charge(self.db, "e1", "DEMO", 8000))
        self.assertEqual(self.db.execute("SELECT balance FROM wallets").fetchone()[0], 2000)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM transactions").fetchone()[0], 1)

    def test_insufficient(self):
        result = charge(self.db, "e2", "DEMO", 11000)
        self.assertEqual(result["status"], "LOW_BALANCE")
        self.assertEqual(result["after_balance"], 10000)

    def test_unknown(self):
        self.assertEqual(charge(self.db, "e3", "MISSING", 100)["status"], "UNKNOWN_ACCOUNT")

    def test_conflicting_retry(self):
        charge(self.db, "e4", "DEMO", 500)
        with self.assertRaises(ValueError):
            charge(self.db, "e4", "DEMO", 600)
        self.assertEqual(self.db.execute("SELECT balance FROM wallets").fetchone()[0], 9500)

    def test_invalid_charge(self):
        for fare in [-1, 1.1, True]:
            with self.assertRaises(ValueError):
                charge(self.db, "bad", "DEMO", fare)

    def test_plate(self):
        self.assertEqual(normalize_plate("dl 01 ab-1234"), "DL01AB1234")
        self.assertIsNone(normalize_plate(""))
        self.assertIsNone(normalize_plate("DL01AB12345"))


if __name__ == "__main__":
    unittest.main()
