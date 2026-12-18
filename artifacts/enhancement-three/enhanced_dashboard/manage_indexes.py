"""
CS-499 Computer Science Capstone
Milestone Four - Enhancement Three: Databases
Author: Annie Carolina Rosario Pena

Creates MongoDB indexes to support application query
patterns and improve database retrieval efficiency.
"""

import logging

from pymongo import ASCENDING
from database import AnimalShelter


INDEX_DEFINITIONS = [
    (
        "idx_rescue_category",
        [
            ("animal_type", ASCENDING),
            ("sex_upon_outcome", ASCENDING),
            ("breed", ASCENDING),
            ("age_upon_outcome_in_weeks", ASCENDING)
        ]
    ),
    (
        "idx_breed_age",
        [
            ("breed", ASCENDING),
            ("age_upon_outcome_in_weeks", ASCENDING)
        ]
    ),
    (
        "idx_age",
        [
            ("age_upon_outcome_in_weeks", ASCENDING)
        ]
    ),
    (
        "idx_animal_id",
        [
            ("animal_id", ASCENDING)
        ]
    )
]


def create_indexes(shelter):
    """Create and verify indexes in the development database."""

    if (
        shelter.db_name != "aac_capstone"
        or shelter.collection_name != "animals"
    ):
        raise RuntimeError(
            "Index creation is restricted to "
            "aac_capstone.animals."
        )

    original_count = shelter.collection.count_documents({})

    if original_count == 0:
        raise RuntimeError(
            "The development collection is empty."
        )

    print("=" * 70)
    print("GRAZIOSO SALVARE DATABASE INDEX MANAGEMENT")
    print("=" * 70)

    print("Database:", shelter.db_name)
    print("Collection:", shelter.collection_name)
    print("Documents before indexing:", original_count)

    print("\nExisting indexes:")

    for name in shelter.collection.index_information():
        print(" -", name)

    print("\nCreating application indexes:")

    for index_name, fields in INDEX_DEFINITIONS:

        created_index = shelter.collection.create_index(
            fields,
            name=index_name,
            unique=False
        )

        print("Index ready:", created_index)

    current_indexes = shelter.collection.index_information()

    print("\nVerifying index definitions:")

    for index_name, fields in INDEX_DEFINITIONS:

        if index_name not in current_indexes:
            raise AssertionError(
                f"Missing index: {index_name}"
            )

        actual_fields = current_indexes[index_name]["key"]

        if list(actual_fields) != fields:
            raise AssertionError(
                f"Incorrect index definition: {index_name}"
            )

        if current_indexes[index_name].get("unique", False):
            raise AssertionError(
                f"Unexpected unique index: {index_name}"
            )

        print("Verified:", index_name)

    final_count = shelter.collection.count_documents({})

    if original_count != final_count:
        raise AssertionError(
            "Document count changed during indexing."
        )

    print("\nFinal index inventory:")

    for name, details in current_indexes.items():

        print(f"\nIndex: {name}")
        print("Fields:", details["key"])

    print("\nDocuments after indexing:", final_count)
    print("Total indexes:", len(current_indexes))

    print("\n" + "=" * 70)
    print("ALL INDEX VALIDATIONS PASSED")
    print("=" * 70)

    return current_indexes


def main():
    """Initialize the database and manage indexes."""

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )

    shelter = AnimalShelter()

    try:
        create_indexes(shelter)

    finally:
        shelter.close()


if __name__ == "__main__":
    main()