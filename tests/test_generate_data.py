"""Smoke tests for the deterministic synthetic source-data generator."""
import unittest

from scripts.generate_data import SEED, build, validate


class GeneratorSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = build(SEED)
        cls.qa = validate(cls.tables)

    def test_expected_source_tables_and_order_volume(self):
        self.assertEqual(len(self.tables), 15)
        self.assertEqual(len(self.tables["orders"]), 42608)

    def test_all_generator_qa_checks_pass(self):
        failures = self.qa.loc[~self.qa["passed"]]
        self.assertTrue(failures.empty, failures.to_string(index=False))
        self.assertEqual(len(self.qa), 22)

    def test_order_dates_cover_first_and_last_day_of_each_month(self):
        check = self.qa.loc[self.qa["check"].eq("orders span full calendar month"), "passed"]
        self.assertEqual(len(check), 1)
        self.assertTrue(bool(check.iloc[0]))

    def test_customers_without_successful_delivery_keep_null_acquisition_date(self):
        customers = self.tables["customers"]
        self.assertTrue(customers.loc[customers["acquired_at"].isna()].shape[0] > 0)


if __name__ == "__main__":
    unittest.main()
