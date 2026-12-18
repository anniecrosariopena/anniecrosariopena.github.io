"""
Performance benchmark for the rescue candidate ranking algorithm.

Measures ranking execution time across different dataset sizes
using synthetic animal records without requiring database access.
"""

import random
import time
from statistics import median

from ranking_service import RankingService
from rescue_service import RESCUE_CRITERIA


DATASET_SIZES = [100, 1000, 5000, 10000, 50000]
REPETITIONS = 5


def generate_candidates(size):
    """Generate reproducible, eligible Water Rescue candidates."""

    rng = random.Random(42)
    criteria = RESCUE_CRITERIA["Water"]
    candidates = []

    for index in range(size):
        candidate = {
            "_id": f"record_{index:06d}",
            "animal_id": f"A{index:06d}",
            "animal_type": "Dog",
            "breed": rng.choice(criteria["breeds"]),
            "sex_upon_outcome": criteria["sex"],
            "age_upon_outcome_in_weeks": round(
                rng.uniform(
                    criteria["min_age"],
                    criteria["max_age"]
                ),
                2
            )
        }

        candidates.append(candidate)

    rng.shuffle(candidates)

    return candidates


def verify_results(ranked_candidates, expected_size):
    """Verify record count, ranking order, and score boundaries."""

    assert len(ranked_candidates) == expected_size, (
        "Unexpected number of ranked candidates."
    )

    for index, candidate in enumerate(ranked_candidates):
        assert candidate["rank"] == index + 1, (
            "Incorrect ranking position."
        )

        assert 0 <= candidate["total_score"] <= 100, (
            "Score outside expected boundaries."
        )

        if index > 0:
            previous_score = ranked_candidates[index - 1]["total_score"]
            current_score = candidate["total_score"]

            assert previous_score >= current_score, (
                "Candidates are not sorted correctly."
            )


def run_benchmark():
    """Execute and report ranking performance benchmarks."""

    ranking_service = RankingService()

    print("=" * 75)
    print("GRAZIOSO SALVARE - RANKING PERFORMANCE BENCHMARK")
    print("=" * 75)

    print("Rescue category: Water Rescue")
    print("Preferred breed: Newfoundland")
    print("Preferred age: 80 weeks")
    print("Breed weight: 60%")
    print("Age weight: 40%")
    print(f"Repetitions per dataset: {REPETITIONS}")

    print("-" * 75)

    print(
        f"{'Records':>10}"
        f"{'Minimum (ms)':>18}"
        f"{'Median (ms)':>18}"
        f"{'Maximum (ms)':>18}"
    )

    print("-" * 75)

    for size in DATASET_SIZES:
        candidates = generate_candidates(size)
        execution_times = []

        for _ in range(REPETITIONS):

            start_time = time.perf_counter()

            ranked_candidates = ranking_service.rank_candidates(
                candidates=candidates,
                category="Water",
                preferred_breed="Newfoundland",
                preferred_age=80,
                breed_weight=60
            )

            end_time = time.perf_counter()

            elapsed_ms = (end_time - start_time) * 1000
            execution_times.append(elapsed_ms)

            verify_results(ranked_candidates, size)

        print(
            f"{size:>10,}"
            f"{min(execution_times):>18.3f}"
            f"{median(execution_times):>18.3f}"
            f"{max(execution_times):>18.3f}"
        )

    print("-" * 75)
    print("ALL PERFORMANCE BENCHMARK VALIDATIONS PASSED")
    print("=" * 75)

    print("\nAlgorithm Complexity Analysis:")
    print("Candidate validation and scoring: O(n)")
    print("Candidate sorting: O(n log n) worst case")
    print("Ranking position assignment: O(n)")
    print("Overall time complexity: O(n log n) worst case")
    print("Additional space complexity: O(n)")


if __name__ == "__main__":
    run_benchmark()