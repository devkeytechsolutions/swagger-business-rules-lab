import unittest
from lab import SPEC, evaluate

EXAMPLE = SPEC["paths"]["/quotes"]["post"]["requestBody"]["content"]["application/json"]["example"]


class QuoteTests(unittest.TestCase):
    def test_no_rule(self):
        self.assertEqual(evaluate(EXAMPLE), (59, "Unknown (ask for the age rule)"))

    def test_boundary(self):
        for day, expected in [(1, "Ineligible"), (2, "Eligible"), (3, "Eligible")]:
            with self.subTest(day=day):
                payload = dict(EXAMPLE, policyStartDate=f"2026-03-0{day}")
                self.assertEqual(evaluate(payload, 60), (58 + day, expected))

    def test_change_rule(self):
        self.assertEqual(evaluate(EXAMPLE, 59), (59, "Eligible"))

    def test_invalid_dates(self):
        for value in [None, "", "2026-02-29", "20260101", 123]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                evaluate(dict(EXAMPLE, dateOfBirth=value), 60)

    def test_missing_field(self):
        with self.assertRaises(ValueError):
            evaluate({"dateOfBirth": "2026-01-01"})

    def test_leap_day(self):
        self.assertEqual(evaluate({"dateOfBirth": "2024-01-01",
                                   "policyStartDate": "2024-03-01"}, 60), (60, "Eligible"))
