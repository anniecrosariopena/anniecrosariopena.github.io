import math
import logging

from database import AnimalShelter


# Rescue requirements from the original client specifications
RESCUE_CRITERIA = {
    "Water": {
        "breeds": [
            "Labrador Retriever Mix",
            "Chesapeake Bay Retriever",
            "Newfoundland"
        ],
        "sex": "Intact Female",
        "min_age": 26,
        "max_age": 156
    },

    "Mountain": {
        "breeds": [
            "German Shepherd",
            "Alaskan Malamute",
            "Old English Sheepdog",
            "Siberian Husky",
            "Rottweiler"
        ],
        "sex": "Intact Male",
        "min_age": 26,
        "max_age": 156
    },

    "Disaster": {
        "breeds": [
            "Doberman Pinscher",
            "German Shepherd",
            "Golden Retriever",
            "Bloodhound",
            "Rottweiler"
        ],
        "sex": "Intact Male",
        "min_age": 20,
        "max_age": 300
    }
}


class RescueService:
    """Manages rescue candidate searches and comparisons."""

    def __init__(self, shelter: AnimalShelter):
        self.shelter = shelter

    def get_rescue_categories(self):
        """Return the available rescue categories."""
        return list(RESCUE_CRITERIA.keys())

    def build_rescue_query(self, category):
        """Build a query using the selected rescue criteria."""

        # Return all records when Reset is selected.
        if category == "Reset":
            return {}

        # Validate the selected rescue category.
        if category not in RESCUE_CRITERIA:
            raise ValueError("Invalid rescue category.")

        # Retrieve the selected rescue criteria.
        criteria = RESCUE_CRITERIA[category]

        # Construct the MongoDB query.
        query = {
            "animal_type": "Dog",
            "breed": {"$in": criteria["breeds"]},
            "sex_upon_outcome": criteria["sex"],
            "age_upon_outcome_in_weeks": {
                "$gte": criteria["min_age"],
                "$lte": criteria["max_age"]
            }
        }

        return query

    def search_candidates(
        self,
        category="Reset",
        breed=None,
        min_age=None,
        max_age=None
    ):
        """Search animal records using customizable criteria."""

        # Build the initial rescue query.
        query = self.build_rescue_query(category)

        # Validate optional age values.
        for age in (min_age, max_age):
            if age is not None:
                if (
                    isinstance(age, bool)
                    or not isinstance(age, (int, float))
                    or not math.isfinite(age)
                    or age < 0
                ):
                    raise ValueError(
                        "Age must be a valid nonnegative number."
                    )

        # Validate the requested age range.
        if min_age is not None and max_age is not None:
            if min_age > max_age:
                raise ValueError(
                    "Minimum age cannot exceed maximum age."
                )

        # Preserve existing rescue category restrictions.
        filters = [query] if query else []

        # Apply the optional breed filter.
        if breed is not None:
            if not isinstance(breed, str):
                raise ValueError("Breed must be a string.")

            if breed.strip():
                filters.append({"breed": breed.strip()})

        # Apply optional age filters.
        age_filter = {}

        if min_age is not None:
            age_filter["$gte"] = min_age

        if max_age is not None:
            age_filter["$lte"] = max_age

        if age_filter:
            filters.append({
                "age_upon_outcome_in_weeks": age_filter
            })

        # Combine all search conditions.
        if filters:
            query = {"$and": filters}
        else:
            query = {}

        # Log the search operation.
        logging.info(
            "Searching candidates for category: %s",
            category
        )

        # Retrieve matching animal records.
        return self.shelter.read(query)

    def compare_candidates(self, animal_ids):
        """Retrieve selected animals for comparison."""

        # Validate the selected animal IDs.
        if not isinstance(animal_ids, list):
            raise ValueError("Animal IDs must be provided as a list.")

        if not animal_ids:
            return []

        for animal_id in animal_ids:
            if not isinstance(animal_id, str) or not animal_id.strip():
                raise ValueError("Invalid animal ID.")

        # Build the comparison query.
        query = {
            "animal_id": {
                "$in": animal_ids
            }
        }

        # Retrieve the selected animal records.
        logging.info("Retrieving selected candidates for comparison.")

        return self.shelter.read(query)