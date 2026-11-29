
import unittest
from datetime import date
from decimal import Decimal

from app.services.loan_calculator import (
    calculate_loan,
    generate_schedule,
)


class TestLoanCalculator(unittest.TestCase):

    def test_flat_interest_calculation(self):
        result = calculate_loan("10000.00", "2", 6)

        self.assertEqual(result["total_interest"], Decimal("1200.00"))
        self.assertEqual(result["total_repayment"], Decimal("11200.00"))
        self.assertEqual(result["regular_installment"], Decimal("1866.67"))
        self.assertEqual(result["final_installment"], Decimal("1866.65"))

    def test_schedule_has_correct_month_end_dates(self):
        schedule = generate_schedule(
            "10000.00",
            "2",
            6,
            date(2026, 1, 31),
        )

        expected_dates = [
            date(2026, 1, 31),
            date(2026, 2, 28),
            date(2026, 3, 31),
            date(2026, 4, 30),
            date(2026, 5, 31),
            date(2026, 6, 30),
        ]

        self.assertEqual(
            [item["due_date"] for item in schedule],
            expected_dates,
        )

    def test_schedule_totals_exactly(self):
        schedule = generate_schedule(
            "10000.00",
            "2",
            6,
            date(2026, 1, 31),
        )

        total = sum(
            (item["amount_due"] for item in schedule),
            Decimal("0.00"),
        )

        self.assertEqual(total, Decimal("11200.00"))

    def test_zero_interest_loan(self):
        result = calculate_loan("1200.00", "0", 3)

        self.assertEqual(result["total_interest"], Decimal("0.00"))
        self.assertEqual(result["total_repayment"], Decimal("1200.00"))
        self.assertEqual(result["regular_installment"], Decimal("400.00"))

    def test_invalid_loan_terms_are_rejected(self):
        invalid_cases = [
            ("0", "2", 6),
            ("10000", "-1", 6),
            ("10000", "2", 0),
        ]

        for principal, rate, term in invalid_cases:
            with self.subTest(
                principal=principal,
                rate=rate,
                term=term,
            ):
                with self.assertRaises(ValueError):
                    calculate_loan(principal, rate, term)


if __name__ == "__main__":
    unittest.main()
