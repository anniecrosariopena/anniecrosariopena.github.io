import logging
from uuid import uuid4

from database import AnimalShelter


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def test_database():
    """Verify database connectivity and record retrieval."""

    shelter = None

    try:
        # Test database connection
        shelter = AnimalShelter()
        print("PASS: MongoDB connection established.")

        # Test record retrieval
        records = shelter.read({})

        if not isinstance(records, list):
            raise TypeError("Expected a list of animal records.")

        print("PASS: Read operation returned a list.")
        print(f"Total animal records retrieved: {len(records)}")

        # Verify that the database contains records
        if records:
            print("PASS: Animal records are available.")

            print("\nSample animal record:")
            print(records[0])
        else:
            print("WARNING: No animal records were found.")

        # Generate a unique temporary test record
        test_id = f"CAPSTONE_TEST_{uuid4().hex}"

        test_record = {
            "animal_id": test_id,
            "animal_type": "Dog",
            "name": "Capstone Test Animal",
            "breed": "Labrador Retriever Mix",
            "age_upon_outcome_in_weeks": 52,
            "sex_upon_outcome": "Intact Female"
        }

        test_query = {"animal_id": test_id}

        try:
            # Test create operation
            created = shelter.create(test_record)
            assert created is True
            print("PASS: Create operation successful.")

            # Test read operation
            result = shelter.read(test_query)
            assert len(result) == 1
            print("PASS: Temporary record retrieved.")

            # Test update operation
            updated = shelter.update(
                test_query,
                {"name": "Updated Test Animal"}
            )
            assert updated == 1
            print("PASS: Update operation successful.")

            # Verify updated record
            result = shelter.read(test_query)
            assert result[0]["name"] == "Updated Test Animal"
            print("PASS: Updated record verified.")

            # Test delete operation
            deleted = shelter.delete(test_query)
            assert deleted == 1
            print("PASS: Delete operation successful.")

            # Verify record was deleted
            assert shelter.read(test_query) == []
            print("PASS: Temporary record removed.")

        finally:
            # Clean up temporary test record
            shelter.delete(test_query)

    except Exception as error:
        logging.error("Database test failed: %s", error)
        raise

    finally:
        # Close the database connection
        if shelter is not None:
            shelter.close()


if __name__ == "__main__":
    test_database()