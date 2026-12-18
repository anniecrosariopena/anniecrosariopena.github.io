"""
Grazioso Salvare Animal Rescue Dashboard
CS-499 Computer Science Capstone
Enhancement Three: Databases

Automated integration tests for MongoDB aggregation
pipelines and database-side analytics.

Author: Annie Carolina Rosario Pena
"""

import math
import unittest

from collections import Counter
from statistics import mean

from database import AnimalShelter
from analytics_service import AnalyticsService
from rescue_service import RescueService, RESCUE_CRITERIA


class TestAnalyticsService(unittest.TestCase):
    """Validate database aggregation results."""

    @classmethod
    def setUpClass(cls):
        """Initialize shared database resources."""

        cls.shelter = AnimalShelter()
        cls.addClassCleanup(cls.shelter.close)

        if cls.shelter.db_name != "aac_capstone":
            raise RuntimeError(
                "Analytics tests must use the "
                "aac_capstone development database."
            )

        cls.analytics = AnalyticsService(cls.shelter)
        cls.rescue_service = RescueService(cls.shelter)

        cls.records = cls.shelter.read({})

        if not cls.records:
            raise RuntimeError(
                "Development database contains no records."
            )

        cls.total_records = len(cls.records)

        cls.empty_query = {
            "_id": {"$exists": False}
        }

    @staticmethod
    def calculate_distribution(records, field):
        """Calculate an independent Python distribution."""

        distribution = Counter()

        for record in records:
            value = record.get(field)

            if value is None:
                value = "Unknown"

            distribution[value] += 1

        return dict(distribution)

    @staticmethod
    def extract_valid_ages(records):
        """Extract valid numeric ages for comparison."""

        ages = []

        for record in records:
            age = record.get(
                "age_upon_outcome_in_weeks"
            )

            if (
                isinstance(age, (int, float))
                and not isinstance(age, bool)
                and math.isfinite(age)
                and age >= 0
            ):
                ages.append(age)

        return ages

    def test_01_database_connection(self):
        """Verify the development database connection."""

        self.assertEqual(
            self.shelter.db_name,
            "aac_capstone"
        )

        self.assertGreater(self.total_records, 0)

    def test_02_service_initialization(self):
        """Verify analytics service initialization."""

        self.assertIsInstance(
            self.analytics,
            AnalyticsService
        )

        self.assertIs(
            self.analytics.shelter,
            self.shelter
        )

    def test_03_default_query(self):
        """Verify that None becomes an empty query."""

        self.assertEqual(
            self.analytics.validate_query(None),
            {}
        )

    def test_04_valid_query(self):
        """Verify valid query handling."""

        query = {"animal_type": "Dog"}

        result = self.analytics.validate_query(query)

        self.assertEqual(result, query)
        self.assertIsNot(result, query)

    def test_05_invalid_query(self):
        """Reject invalid query types."""

        for query in ["Dog", 100, [], True]:

            with self.subTest(query=query):

                with self.assertRaises(ValueError):
                    self.analytics.validate_query(query)

    def test_06_invalid_pipeline(self):
        """Reject invalid aggregation pipelines."""

        for pipeline in [None, [], {}, "invalid"]:

            with self.subTest(pipeline=pipeline):

                with self.assertRaises(ValueError):
                    self.analytics.execute_pipeline(
                        pipeline
                    )

    def test_07_animal_type_distribution(self):
        """Compare animal type counts with Python."""

        expected = self.calculate_distribution(
            self.records,
            "animal_type"
        )

        results = (
            self.analytics.get_animal_type_distribution()
        )

        actual = {
            row["animal_type"]: row["count"]
            for row in results
        }

        self.assertEqual(actual, expected)

    def test_08_animal_type_total(self):
        """Verify animal type counts cover all records."""

        results = (
            self.analytics.get_animal_type_distribution()
        )

        self.assertEqual(
            sum(row["count"] for row in results),
            self.total_records
        )

    def test_09_breed_distribution(self):
        """Compare breed counts with Python."""

        expected = self.calculate_distribution(
            self.records,
            "breed"
        )

        results = self.analytics.get_breed_distribution()

        actual = {
            row["breed"]: row["count"]
            for row in results
        }

        self.assertEqual(actual, expected)

    def test_10_breed_distribution_total(self):
        """Verify breed counts cover all records."""

        results = self.analytics.get_breed_distribution()

        self.assertEqual(
            sum(row["count"] for row in results),
            self.total_records
        )

    def test_11_breed_distribution_sorting(self):
        """Verify descending breed count order."""

        results = self.analytics.get_breed_distribution()

        counts = [
            row["count"]
            for row in results
        ]

        self.assertEqual(
            counts,
            sorted(counts, reverse=True)
        )

    def test_12_outcome_distribution(self):
        """Compare outcome counts with Python."""

        expected = self.calculate_distribution(
            self.records,
            "outcome_type"
        )

        results = (
            self.analytics.get_outcome_distribution()
        )

        actual = {
            row["outcome_type"]: row["count"]
            for row in results
        }

        self.assertEqual(actual, expected)

    def test_13_outcome_distribution_total(self):
        """Verify outcome counts cover all records."""

        results = (
            self.analytics.get_outcome_distribution()
        )

        self.assertEqual(
            sum(row["count"] for row in results),
            self.total_records
        )

    def test_14_age_record_count(self):
        """Verify the number of valid numeric ages."""

        ages = self.extract_valid_ages(self.records)

        self.assertGreater(len(ages), 0)

        results = self.analytics.get_age_statistics()

        self.assertEqual(
            results["valid_age_records"],
            len(ages)
        )

    def test_15_average_age(self):
        """Compare MongoDB and Python average ages."""

        ages = self.extract_valid_ages(self.records)

        self.assertGreater(len(ages), 0)

        results = self.analytics.get_age_statistics()

        self.assertAlmostEqual(
            results["average_age_weeks"],
            round(mean(ages), 2),
            places=2
        )

    def test_16_minimum_age(self):
        """Verify the minimum animal age."""

        ages = self.extract_valid_ages(self.records)

        self.assertGreater(len(ages), 0)

        results = self.analytics.get_age_statistics()

        self.assertAlmostEqual(
            results["minimum_age_weeks"],
            min(ages),
            places=6
        )

    def test_17_maximum_age(self):
        """Verify the maximum animal age."""

        ages = self.extract_valid_ages(self.records)

        self.assertGreater(len(ages), 0)

        results = self.analytics.get_age_statistics()

        self.assertAlmostEqual(
            results["maximum_age_weeks"],
            max(ages),
            places=6
        )

    def test_18_filtered_animal_distribution(self):
        """Verify aggregation with an animal type filter."""

        query = {"animal_type": "Dog"}

        filtered_records = [
            record
            for record in self.records
            if record.get("animal_type") == "Dog"
        ]

        self.assertGreater(len(filtered_records), 0)

        expected = self.calculate_distribution(
            filtered_records,
            "animal_type"
        )

        results = (
            self.analytics.get_animal_type_distribution(
                query
            )
        )

        actual = {
            row["animal_type"]: row["count"]
            for row in results
        }

        self.assertEqual(actual, expected)

    def test_19_filtered_breed_distribution(self):
        """Verify breed analytics for dogs only."""

        query = {"animal_type": "Dog"}

        filtered_records = [
            record
            for record in self.records
            if record.get("animal_type") == "Dog"
        ]

        expected = self.calculate_distribution(
            filtered_records,
            "breed"
        )

        results = self.analytics.get_breed_distribution(
            query
        )

        actual = {
            row["breed"]: row["count"]
            for row in results
        }

        self.assertEqual(actual, expected)

    def test_20_filtered_age_statistics(self):
        """Verify age statistics for filtered records."""

        query = {"animal_type": "Dog"}

        filtered_records = [
            record
            for record in self.records
            if record.get("animal_type") == "Dog"
        ]

        ages = self.extract_valid_ages(filtered_records)

        self.assertGreater(len(ages), 0)

        results = self.analytics.get_age_statistics(
            query
        )

        self.assertEqual(
            results["valid_age_records"],
            len(ages)
        )

        self.assertAlmostEqual(
            results["average_age_weeks"],
            round(mean(ages), 2),
            places=2
        )

    def test_21_rescue_candidate_counts(self):
        """Verify candidate counts for each rescue category."""

        for category, criteria in RESCUE_CRITERIA.items():

            with self.subTest(category=category):

                expected = []

                for record in self.records:

                    age = record.get(
                        "age_upon_outcome_in_weeks"
                    )

                    if (
                        record.get("animal_type") == "Dog"
                        and record.get("breed")
                        in criteria["breeds"]
                        and record.get("sex_upon_outcome")
                        == criteria["sex"]
                        and isinstance(age, (int, float))
                        and not isinstance(age, bool)
                        and math.isfinite(age)
                        and criteria["min_age"]
                        <= age
                        <= criteria["max_age"]
                    ):
                        expected.append(record)

                results = (
                    self.analytics
                    .get_rescue_category_statistics(
                        category
                    )
                )

                self.assertEqual(
                    results["candidate_count"],
                    len(expected)
                )

    def test_22_rescue_age_statistics(self):
        """Verify rescue category age calculations."""

        for category in RESCUE_CRITERIA:

            with self.subTest(category=category):

                records = (
                    self.rescue_service.search_candidates(
                        category=category
                    )
                )

                ages = self.extract_valid_ages(records)

                results = (
                    self.analytics
                    .get_rescue_category_statistics(
                        category
                    )
                )

                if ages:

                    self.assertAlmostEqual(
                        results["average_age_weeks"],
                        round(mean(ages), 2),
                        places=2
                    )

                    self.assertAlmostEqual(
                        results["minimum_age_weeks"],
                        min(ages),
                        places=6
                    )

                    self.assertAlmostEqual(
                        results["maximum_age_weeks"],
                        max(ages),
                        places=6
                    )

                else:

                    self.assertIsNone(
                        results["average_age_weeks"]
                    )

                    self.assertIsNone(
                        results["minimum_age_weeks"]
                    )

                    self.assertIsNone(
                        results["maximum_age_weeks"]
                    )

    def test_23_unique_rescue_breeds(self):
        """Verify unique breeds in each rescue category."""

        for category in RESCUE_CRITERIA:

            with self.subTest(category=category):

                records = (
                    self.rescue_service.search_candidates(
                        category=category
                    )
                )

                expected_breeds = sorted({
                    record["breed"]
                    for record in records
                })

                results = (
                    self.analytics
                    .get_rescue_category_statistics(
                        category
                    )
                )

                self.assertEqual(
                    results["matching_breeds"],
                    expected_breeds
                )

                self.assertEqual(
                    results["unique_breed_count"],
                    len(expected_breeds)
                )

    def test_24_all_rescue_categories(self):
        """Verify that all rescue categories are returned."""

        results = (
            self.analytics.get_all_rescue_statistics()
        )

        categories = {
            row["category"]
            for row in results
        }

        self.assertEqual(
            categories,
            set(RESCUE_CRITERIA.keys())
        )

        self.assertEqual(
            len(results),
            len(RESCUE_CRITERIA)
        )

    def test_25_invalid_rescue_category(self):
        """Reject unsupported rescue categories."""

        for category in ["Invalid", "Reset", None]:

            with self.subTest(category=category):

                with self.assertRaises(ValueError):

                    self.analytics.get_rescue_category_statistics(
                        category
                    )

    def test_26_empty_distributions(self):
        """Verify graceful handling of empty distributions."""

        self.assertEqual(
            self.analytics.get_animal_type_distribution(
                self.empty_query
            ),
            []
        )

        self.assertEqual(
            self.analytics.get_breed_distribution(
                self.empty_query
            ),
            []
        )

        self.assertEqual(
            self.analytics.get_outcome_distribution(
                self.empty_query
            ),
            []
        )

    def test_27_empty_age_statistics(self):
        """Verify graceful handling of missing age results."""

        results = self.analytics.get_age_statistics(
            self.empty_query
        )

        self.assertEqual(
            results,
            {
                "average_age_weeks": None,
                "minimum_age_weeks": None,
                "maximum_age_weeks": None,
                "valid_age_records": 0
            }
        )

    def test_28_dashboard_summary(self):
        """Verify the consolidated analytics summary."""

        results = self.analytics.get_dashboard_summary()

        expected_keys = {
            "total_records",
            "animal_type_distribution",
            "breed_distribution",
            "outcome_distribution",
            "age_statistics"
        }

        self.assertEqual(
            set(results.keys()),
            expected_keys
        )

        self.assertEqual(
            results["total_records"],
            self.total_records
        )

        for field in [
            "animal_type_distribution",
            "breed_distribution",
            "outcome_distribution"
        ]:

            self.assertEqual(
                sum(
                    row["count"]
                    for row in results[field]
                ),
                self.total_records
            )

    def test_29_filtered_dashboard_summary(self):
        """Verify consolidated statistics with a filter."""

        query = {"animal_type": "Dog"}

        expected_count = sum(
            1
            for record in self.records
            if record.get("animal_type") == "Dog"
        )

        results = (
            self.analytics.get_dashboard_summary(query)
        )

        self.assertEqual(
            results["total_records"],
            expected_count
        )

        for field in [
            "animal_type_distribution",
            "breed_distribution",
            "outcome_distribution"
        ]:

            self.assertEqual(
                sum(
                    row["count"]
                    for row in results[field]
                ),
                expected_count
            )

    def test_30_empty_dashboard_summary(self):
        """Verify a consolidated summary with no matches."""

        results = self.analytics.get_dashboard_summary(
            self.empty_query
        )

        self.assertEqual(results["total_records"], 0)

        self.assertEqual(
            results["animal_type_distribution"],
            []
        )

        self.assertEqual(
            results["breed_distribution"],
            []
        )

        self.assertEqual(
            results["outcome_distribution"],
            []
        )

        self.assertEqual(
            results["age_statistics"]["valid_age_records"],
            0
        )

    def test_31_document_count_preservation(self):
        """Verify that analytics did not change record counts."""

        current_count = (
            self.shelter.collection.count_documents({})
        )

        self.assertEqual(
            current_count,
            self.total_records
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)