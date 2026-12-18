import logging

from database import AnimalShelter
from rescue_service import RescueService, RESCUE_CRITERIA


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def test_rescue_service():
    """Verify rescue candidate search and comparison operations."""

    shelter = None

    try:
        # Initialize the database and service layers.
        shelter = AnimalShelter()
        service = RescueService(shelter)

        print("PASS: Rescue service initialized.")

        # Test available rescue categories.
        categories = service.get_rescue_categories()

        assert set(categories) == {
            "Water", "Mountain", "Disaster"
        }

        print("PASS: Rescue categories retrieved.")
        print(f"Available categories: {categories}")

        # Test Reset search.
        records = service.search_candidates("Reset")

        assert isinstance(records, list)
        assert len(records) > 0

        print("PASS: Reset search successful.")
        print(f"Total animal records: {len(records)}")

        # Test each rescue category.
        for category in categories:
            candidates = service.search_candidates(category)
            criteria = RESCUE_CRITERIA[category]

            assert isinstance(candidates, list)

            for candidate in candidates:
                assert candidate["animal_type"] == "Dog"
                assert candidate["breed"] in criteria["breeds"]
                assert candidate["sex_upon_outcome"] == criteria["sex"]

                age = candidate["age_upon_outcome_in_weeks"]

                assert criteria["min_age"] <= age <= criteria["max_age"]

            print(f"PASS: {category} rescue filtering.")
            print(f"Matching candidates: {len(candidates)}")

            if not candidates:
                print(f"WARNING: No candidates found for {category}.")

        # Test custom breed search.
        breed = records[0]["breed"]

        breed_results = service.search_candidates(
            category="Reset",
            breed=breed
        )

        assert len(breed_results) > 0

        assert all(
            record["breed"] == breed
            for record in breed_results
        )

        print("PASS: Custom breed search.")
        print(f"Matching breed records: {len(breed_results)}")

        # Test custom age range.
        age_results = service.search_candidates(
            category="Reset",
            min_age=20,
            max_age=100
        )

        assert isinstance(age_results, list)
        assert len(age_results) > 0

        assert all(
            20 <= record["age_upon_outcome_in_weeks"] <= 100
            for record in age_results
        )

        print("PASS: Custom age range search.")
        print(f"Matching age records: {len(age_results)}")

        # Test combined category and custom filters.
        water_results = service.search_candidates(
            category="Water",
            min_age=30,
            max_age=100
        )

        criteria = RESCUE_CRITERIA["Water"]

        for record in water_results:
            assert record["animal_type"] == "Dog"
            assert record["breed"] in criteria["breeds"]
            assert record["sex_upon_outcome"] == criteria["sex"]

            age = record["age_upon_outcome_in_weeks"]

            assert criteria["min_age"] <= age <= criteria["max_age"]
            assert 30 <= age <= 100

        print("PASS: Combined rescue and age filtering.")
        print(f"Matching candidates: {len(water_results)}")

        # Test invalid age range.
        try:
            service.search_candidates(
                min_age=100,
                max_age=20
            )
        except ValueError:
            print("PASS: Invalid age range rejected.")
        else:
            raise AssertionError(
                "Invalid age range was accepted."
            )

        # Test negative age.
        try:
            service.search_candidates(min_age=-10)
        except ValueError:
            print("PASS: Negative age rejected.")
        else:
            raise AssertionError(
                "Negative age was accepted."
            )

        # Test invalid rescue category.
        try:
            service.search_candidates("InvalidCategory")
        except ValueError:
            print("PASS: Invalid rescue category rejected.")
        else:
            raise AssertionError(
                "Invalid rescue category was accepted."
            )

        # Select two unique animal IDs for comparison.
        animal_ids = list(dict.fromkeys(
            record["animal_id"]
            for record in records
            if isinstance(record.get("animal_id"), str)
            and record["animal_id"].strip()
        ))[:2]

        assert len(animal_ids) == 2

        comparison = service.compare_candidates(animal_ids)

        assert isinstance(comparison, list)

        assert {
            record["animal_id"]
            for record in comparison
        } == set(animal_ids)

        print("PASS: Candidate comparison successful.")

        for candidate in comparison:
            print(
                f"Animal ID: {candidate.get('animal_id')} | "
                f"Name: {candidate.get('name')} | "
                f"Breed: {candidate.get('breed')}"
            )

        # Test empty comparison.
        assert service.compare_candidates([]) == []

        print("PASS: Empty comparison handled correctly.")

        # Test invalid comparison input.
        try:
            service.compare_candidates("InvalidInput")
        except ValueError:
            print("PASS: Invalid comparison input rejected.")
        else:
            raise AssertionError(
                "Invalid comparison input was accepted."
            )

        print("\nALL RESCUE SERVICE TESTS PASSED.")

    except Exception as error:
        logging.error("Rescue service test failed: %s", error)
        raise

    finally:
        # Close the database connection.
        if shelter is not None:
            shelter.close()


if __name__ == "__main__":
    test_rescue_service()