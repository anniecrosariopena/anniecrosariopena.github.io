import unittest

from ranking_service import RankingService


class TestRankingService(unittest.TestCase):
    """Automated tests for the rescue candidate ranking service."""

    def setUp(self):
        """Initialize the ranking service and sample candidate."""
        self.ranking_service = RankingService()

        self.candidate = {
            "animal_id": "A001",
            "animal_type": "Dog",
            "breed": "Newfoundland",
            "sex_upon_outcome": "Intact Female",
            "age_upon_outcome_in_weeks": 80
        }

        self.preferences = self.ranking_service.validate_preferences(
            "Water",
            "Newfoundland",
            80,
            60
        )

    def test_perfect_preference_match(self):
        """Verify that a perfect match receives 100 points."""
        scores = self.ranking_service.calculate_score(
            self.candidate,
            self.preferences
        )

        self.assertAlmostEqual(scores["breed_score"], 60)
        self.assertAlmostEqual(scores["age_score"], 40)
        self.assertAlmostEqual(scores["total_score"], 100)

    def test_invalid_category(self):
        """Verify that an invalid rescue category is rejected."""
        with self.assertRaises(ValueError):
            self.ranking_service.validate_preferences(
                "Reset",
                "Newfoundland",
                80,
                60
            )

    def test_empty_candidates(self):
        """Verify that an empty candidate list returns no results."""
        ranked = self.ranking_service.rank_candidates(
            [],
            "Water",
            "Newfoundland",
            80,
            60
        )

        self.assertEqual(ranked, [])

    def test_valid_preferences(self):
        """Verify that preference weights are calculated correctly."""
        self.assertEqual(self.preferences["category"], "Water")
        self.assertEqual(self.preferences["preferred_breed"], "Newfoundland")
        self.assertEqual(self.preferences["preferred_age"], 80)
        self.assertEqual(self.preferences["breed_weight"], 60)
        self.assertEqual(self.preferences["age_weight"], 40)

    def test_invalid_preferred_breed(self):
        """Reject breeds outside the selected rescue category."""
        with self.assertRaises(ValueError):
            self.ranking_service.validate_preferences(
                "Water", "German Shepherd", 80, 60
            )

        # Preference validation tests

    def test_nonnumeric_age(self):
            """Reject a preferred age provided as a string."""
            with self.assertRaises(ValueError):
                self.ranking_service.validate_preferences(
                    "Water", "Newfoundland", "80", 60
                )

    def test_age_out_of_range(self):
            """Reject a preferred age outside the category range."""
            with self.assertRaises(ValueError):
                self.ranking_service.validate_preferences(
                    "Water", "Newfoundland", 200, 60
                )

    def test_nonnumeric_weight(self):
            """Reject a breed weight provided as a string."""
            with self.assertRaises(ValueError):
                self.ranking_service.validate_preferences(
                    "Water", "Newfoundland", 80, "60"
                )

    def test_weight_out_of_range(self):
            """Reject a breed weight greater than 100."""
            with self.assertRaises(ValueError):
                self.ranking_service.validate_preferences(
                    "Water", "Newfoundland", 80, 120
                )

        # Candidate eligibility tests

    def test_eligible_candidate(self):
            """Verify that a valid candidate is eligible."""
            self.assertTrue(
                self.ranking_service.is_eligible_candidate(
                    self.candidate,
                    self.preferences["criteria"]
                )
            )

    def test_ineligible_animal_type(self):
            """Reject an animal that is not a dog."""
            candidate = dict(self.candidate, animal_type="Cat")

            self.assertFalse(
                self.ranking_service.is_eligible_candidate(
                    candidate,
                    self.preferences["criteria"]
                )
            )

    def test_ineligible_breed(self):
            """Reject a breed outside the rescue category."""
            candidate = dict(self.candidate, breed="German Shepherd")

            self.assertFalse(
                self.ranking_service.is_eligible_candidate(
                    candidate,
                    self.preferences["criteria"]
                )
            )

    def test_ineligible_sex(self):
            """Reject a candidate that does not meet sex criteria."""
            candidate = dict(
                self.candidate,
                sex_upon_outcome="Intact Male"
            )

            self.assertFalse(
                self.ranking_service.is_eligible_candidate(
                    candidate,
                    self.preferences["criteria"]
                )
            )

    def test_ineligible_age(self):
            """Reject a candidate outside the eligible age range."""
            candidate = dict(
                self.candidate,
                age_upon_outcome_in_weeks=200
            )

            self.assertFalse(
                self.ranking_service.is_eligible_candidate(
                    candidate,
                    self.preferences["criteria"]
                )
            )

    def test_missing_animal_id(self):
            """Reject a candidate without an animal ID."""
            candidate = self.candidate.copy()
            candidate.pop("animal_id")

            self.assertFalse(
                self.ranking_service.is_eligible_candidate(
                    candidate,
                    self.preferences["criteria"]
                )
            )

    def test_invalid_record_structure(self):
            """Reject a candidate that is not a dictionary."""
            self.assertFalse(
                self.ranking_service.is_eligible_candidate(
                    "Invalid candidate",
                    self.preferences["criteria"]
                )
            )

        # Weighted scoring tests

    def test_preferred_breed_different_age(self):
            """Verify scoring for a preferred breed with a different age."""
            candidate = dict(
                self.candidate,
                age_upon_outcome_in_weeks=106
            )

            scores = self.ranking_service.calculate_score(
                candidate,
                self.preferences
            )

            self.assertAlmostEqual(scores["breed_score"], 60)
            self.assertAlmostEqual(scores["age_score"], 32)
            self.assertAlmostEqual(scores["total_score"], 92)

    def test_different_breed_preferred_age(self):
            """Verify scoring for a different breed at the preferred age."""
            candidate = dict(
                self.candidate,
                breed="Labrador Retriever Mix"
            )

            scores = self.ranking_service.calculate_score(
                candidate,
                self.preferences
            )

            self.assertAlmostEqual(scores["breed_score"], 0)
            self.assertAlmostEqual(scores["age_score"], 40)
            self.assertAlmostEqual(scores["total_score"], 40)

    def test_different_breed_different_age(self):
            """Verify scoring when neither preference is an exact match."""
            candidate = dict(
                self.candidate,
                breed="Labrador Retriever Mix",
                age_upon_outcome_in_weeks=106
            )

            scores = self.ranking_service.calculate_score(
                candidate,
                self.preferences
            )

            self.assertAlmostEqual(scores["breed_score"], 0)
            self.assertAlmostEqual(scores["age_score"], 32)
            self.assertAlmostEqual(scores["total_score"], 32)

    def test_age_only_weighting(self):
            """Verify scoring when age receives all available weight."""
            preferences = self.ranking_service.validate_preferences(
                "Water", "Newfoundland", 80, 0
            )

            candidate = dict(
                self.candidate,
                breed="Labrador Retriever Mix"
            )

            scores = self.ranking_service.calculate_score(
                candidate,
                preferences
            )

            self.assertAlmostEqual(scores["breed_score"], 0)
            self.assertAlmostEqual(scores["age_score"], 100)
            self.assertAlmostEqual(scores["total_score"], 100)

    def test_breed_only_weighting(self):
            """Verify scoring when breed receives all available weight."""
            preferences = self.ranking_service.validate_preferences(
                "Water", "Newfoundland", 80, 100
            )

            candidate = dict(
                self.candidate,
                age_upon_outcome_in_weeks=106
            )

            scores = self.ranking_service.calculate_score(
                candidate,
                preferences
            )

            self.assertAlmostEqual(scores["breed_score"], 100)
            self.assertAlmostEqual(scores["age_score"], 0)
            self.assertAlmostEqual(scores["total_score"], 100)

        # Sorting and ranking tests

    def test_descending_score_order(self):
            """Verify that candidates are sorted by descending score."""
            candidates = [
                dict(
                    self.candidate,
                    animal_id="A002",
                    age_upon_outcome_in_weeks=106
                ),
                dict(
                    self.candidate,
                    animal_id="A003",
                    breed="Labrador Retriever Mix"
                ),
                self.candidate.copy()
            ]

            ranked = self.ranking_service.rank_candidates(
                candidates, "Water", "Newfoundland", 80, 60
            )

            self.assertEqual(
                [record["animal_id"] for record in ranked],
                ["A001", "A002", "A003"]
            )

            self.assertEqual(
                [record["total_score"] for record in ranked],
                [100, 92, 40]
            )

    def test_animal_id_tie_breaking(self):
            """Verify that equal scores are sorted by animal ID."""
            candidates = [
                dict(self.candidate, animal_id="A003"),
                dict(self.candidate, animal_id="A001"),
                dict(self.candidate, animal_id="A002")
            ]

            ranked = self.ranking_service.rank_candidates(
                candidates, "Water", "Newfoundland", 80, 60
            )

            self.assertEqual(
                [record["animal_id"] for record in ranked],
                ["A001", "A002", "A003"]
            )

    def test_record_id_tie_breaking(self):
            """Verify record ID ordering when animal IDs and scores match."""
            candidates = [
                dict(self.candidate, _id="003"),
                dict(self.candidate, _id="001"),
                dict(self.candidate, _id="002")
            ]

            ranked = self.ranking_service.rank_candidates(
                candidates, "Water", "Newfoundland", 80, 60
            )

            self.assertEqual(
                [record["_id"] for record in ranked],
                ["001", "002", "003"]
            )

    def test_exclude_ineligible_candidates(self):
            """Verify that ineligible candidates are excluded."""
            candidates = [
                self.candidate.copy(),
                dict(
                    self.candidate,
                    animal_id="A002",
                    animal_type="Cat"
                ),
                dict(
                    self.candidate,
                    animal_id="A003",
                    age_upon_outcome_in_weeks=200
                )
            ]

            ranked = self.ranking_service.rank_candidates(
                candidates, "Water", "Newfoundland", 80, 60
            )

            self.assertEqual(len(ranked), 1)
            self.assertEqual(ranked[0]["animal_id"], "A001")

    def test_preserve_original_records(self):
            """Verify that ranking does not modify original records."""
            original = self.candidate.copy()

            ranked = self.ranking_service.rank_candidates(
                [self.candidate],
                "Water", "Newfoundland", 80, 60
            )

            self.assertEqual(self.candidate, original)
            self.assertNotIn("total_score", self.candidate)
            self.assertNotIn("rank", self.candidate)
            self.assertNotIn("score_explanation", self.candidate)
            self.assertIsNot(ranked[0], self.candidate)
            self.assertAlmostEqual(ranked[0]["total_score"], 100)

    def test_sequential_ranking_positions(self):
            """Verify that candidates receive sequential ranking positions."""
            candidates = [
                dict(
                    self.candidate,
                    animal_id="A002",
                    age_upon_outcome_in_weeks=106
                ),
                self.candidate.copy(),
                dict(
                    self.candidate,
                    animal_id="A003",
                    breed="Labrador Retriever Mix"
                )
            ]

            ranked = self.ranking_service.rank_candidates(
                candidates, "Water", "Newfoundland", 80, 60
            )

            self.assertEqual(
                [record["rank"] for record in ranked],
                [1, 2, 3]
            )

    def test_score_explanation(self):
            """Verify that the score explanation is accurate."""
            candidate = dict(
                self.candidate,
                age_upon_outcome_in_weeks=106
            )

            ranked = self.ranking_service.rank_candidates(
                [candidate],
                "Water", "Newfoundland", 80, 60
            )

            self.assertEqual(
                ranked[0]["score_explanation"],
                "Breed: 60.00/60.00; Age: 32.00/40.00"
            )

    def test_tied_ranking_positions(self):
            """Verify unique ranking positions for candidates with tied scores."""
            candidates = [
                dict(self.candidate, animal_id="A003"),
                dict(self.candidate, animal_id="A001"),
                dict(self.candidate, animal_id="A002")
            ]

            ranked = self.ranking_service.rank_candidates(
                candidates, "Water", "Newfoundland", 80, 60
            )

            self.assertEqual(
                [
                    (record["rank"], record["animal_id"])
                    for record in ranked
                ],
                [(1, "A001"), (2, "A002"), (3, "A003")]
            )

if __name__ == "__main__":
    unittest.main(verbosity=2)
