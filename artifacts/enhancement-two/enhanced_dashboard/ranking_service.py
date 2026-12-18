import math

from rescue_service import RESCUE_CRITERIA


class RankingService:
    """Ranks eligible rescue candidates using weighted preferences."""

    def validate_preferences(
            self,
            category,
            preferred_breed,
            preferred_age,
            breed_weight=60
    ):
        """Validate user-defined ranking preferences."""

        # Validate the selected rescue category.
        if (
                not isinstance(category, str)
                or category not in RESCUE_CRITERIA
        ):
            raise ValueError("Invalid rescue category.")

        # Retrieve the rescue category criteria.
        criteria = RESCUE_CRITERIA[category]

        # Validate the preferred breed.
        if (
                not isinstance(preferred_breed, str)
                or preferred_breed not in criteria["breeds"]
        ):
            raise ValueError(
                "Preferred breed must be eligible for the selected rescue category."
            )

        # Validate the preferred age.
        if (
                isinstance(preferred_age, bool)
                or not isinstance(preferred_age, (int, float))
                or not math.isfinite(preferred_age)
        ):
            raise ValueError("Preferred age must be a valid number.")

        # Validate the preferred age range.
        if not criteria["min_age"] <= preferred_age <= criteria["max_age"]:
            raise ValueError("Preferred age is outside the allowed age range.")

        # Validate the breed weight.
        if (
                isinstance(breed_weight, bool)
                or not isinstance(breed_weight, (int, float))
                or not math.isfinite(breed_weight)
        ):
            raise ValueError("Breed weight must be a valid number.")

        # Validate the breed weight range.
        if not 0 <= breed_weight <= 100:
            raise ValueError("Breed weight must be between 0 and 100.")

        # Calculate the complementary age weight.
        age_weight = 100 - breed_weight

        # Return the validated ranking preferences.
        return {
            "category": category,
            "preferred_breed": preferred_breed,
            "preferred_age": preferred_age,
            "breed_weight": breed_weight,
            "age_weight": age_weight,
            "criteria": criteria
        }

    def is_eligible_candidate(self, candidate, criteria):
        """Determine whether a candidate meets the rescue eligibility criteria."""

        # Validate the candidate record structure.
        if not isinstance(candidate, dict):
            return False

        # Retrieve the candidate's information.
        animal_type = candidate.get("animal_type")
        breed = candidate.get("breed")
        sex = candidate.get("sex_upon_outcome")
        age = candidate.get("age_upon_outcome_in_weeks")
        animal_id = candidate.get("animal_id")

        # Validate the animal type.
        if animal_type != "Dog":
            return False

        # Validate the candidate's breed.
        if breed not in criteria["breeds"]:
            return False

        # Validate the candidate's sex.
        if sex != criteria["sex"]:
            return False

        # Validate the candidate's age.
        if (
                isinstance(age, bool)
                or not isinstance(age, (int, float))
                or not math.isfinite(age)
        ):
            return False

        # Validate the candidate's age range.
        if not criteria["min_age"] <= age <= criteria["max_age"]:
            return False

        # Validate the animal ID.
        if not isinstance(animal_id, str) or not animal_id.strip():
            return False

        # Candidate meets all rescue eligibility requirements.
        return True

    def calculate_score(self, candidate, preferences):
        """Calculate a weighted preference score for an eligible candidate."""

        # Retrieve the candidate's information.
        breed = candidate["breed"]
        age = candidate["age_upon_outcome_in_weeks"]

        # Retrieve the validated ranking preferences.
        preferred_breed = preferences["preferred_breed"]
        preferred_age = preferences["preferred_age"]
        breed_weight = preferences["breed_weight"]
        age_weight = preferences["age_weight"]
        criteria = preferences["criteria"]

        # Calculate the weighted breed score.
        breed_score = breed_weight if breed == preferred_breed else 0

        # Calculate the permitted age range.
        age_range = criteria["max_age"] - criteria["min_age"]

        # Calculate the difference from the preferred age.
        age_difference = abs(age - preferred_age)

        # Calculate the weighted age score.
        age_score = age_weight * max(0, 1 - age_difference / age_range)

        # Calculate the total weighted preference score.
        total_score = breed_score + age_score

        # Return the calculated preference scores.
        return {
            "breed_score": breed_score,
            "age_score": age_score,
            "total_score": total_score
        }

    def rank_candidates(
            self,
            candidates,
            category,
            preferred_breed,
            preferred_age,
            breed_weight=60
    ):
        """Rank eligible rescue candidates using weighted preferences."""

        preferences = self.validate_preferences(
            category,
            preferred_breed,
            preferred_age,
            breed_weight
        )

        if not isinstance(candidates, list):
            raise ValueError("Candidates must be provided as a list.")

        ranked_candidates = []

        for candidate in candidates:
            if not self.is_eligible_candidate(
                    candidate, preferences["criteria"]
            ):
                continue
            # Check candidate eligibility.

            # Skip ineligible candidates.

            # Calculate the weighted scores.
            scores = self.calculate_score(candidate, preferences)

            # Copy the original candidate dictionary.
            ranked_candidate = candidate.copy()

            # Add the calculated scores to the copy.
            ranked_candidate.update(scores)

            # Append the updated record to ranked_candidates.
            ranked_candidates.append(ranked_candidate)

            # Sort candidates by score and resolve ties.
        ranked_candidates.sort(
                key=lambda record: (
                    -record["total_score"],
                    record["animal_id"],
                    str(record.get("_id", ""))
                )
            )

        for position, record in enumerate(ranked_candidates, start=1):
            record["rank"] = position
            record["score_explanation"] = (
                f"Breed: {record['breed_score']:.2f}/{preferences['breed_weight']:.2f}; "
                f"Age: {record['age_score']:.2f}/{preferences['age_weight']:.2f}"
            )

            # Return the sorted candidate records.
        return ranked_candidates
