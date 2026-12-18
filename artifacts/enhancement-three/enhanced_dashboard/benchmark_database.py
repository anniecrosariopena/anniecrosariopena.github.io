"""
CS-499 Computer Science Capstone
Milestone Four - Enhancement Three: Databases
Author: Annie Carolina Rosario Pena

Evaluates MongoDB query performance before and after
implementing custom indexes.
"""

import json
import statistics
import time
from pathlib import Path

from database import AnimalShelter
from rescue_service import RescueService


BENCHMARK_RUNS = 5

RESULTS_DIRECTORY = (
    Path(__file__).resolve().parent.parent / "benchmark_results"
)


def get_query_stages(plan):
    """Recursively identify stages in a MongoDB execution plan."""

    stages = []

    if isinstance(plan, dict):
        if "stage" in plan:
            stages.append(plan["stage"])

        for value in plan.values():
            stages.extend(get_query_stages(value))

    elif isinstance(plan, list):
        for item in plan:
            stages.extend(get_query_stages(item))

    return list(dict.fromkeys(stages))


def explain_query(shelter, query):
    """Retrieve detailed MongoDB query execution statistics."""

    explanation = shelter.database.command(
        "explain",
        {
            "find": shelter.collection_name,
            "filter": query
        },
        verbosity="executionStats"
    )

    execution_stats = explanation["executionStats"]

    winning_plan = explanation["queryPlanner"]["winningPlan"]

    return {
        "records_returned": execution_stats["nReturned"],
        "documents_examined": execution_stats["totalDocsExamined"],
        "index_keys_examined": execution_stats["totalKeysExamined"],
        "execution_time_ms": execution_stats["executionTimeMillis"],
        "query_stages": get_query_stages(winning_plan)
    }


def build_benchmark_queries(shelter):
    """Build representative queries used by the application."""

    rescue_service = RescueService(shelter)

    sample_record = shelter.collection.find_one(
        {
            "animal_id": {
                "$type": "string",
                "$ne": ""
            }
        }
    )

    if sample_record is None:
        raise RuntimeError("No valid animal ID was found.")

    return {
        "All Animal Records": {},

        "Water Rescue": rescue_service.build_rescue_query(
            "Water"
        ),

        "Mountain Rescue": rescue_service.build_rescue_query(
            "Mountain"
        ),

        "Disaster Rescue": rescue_service.build_rescue_query(
            "Disaster"
        ),

        "Custom Breed Search": {
            "breed": "Labrador Retriever Mix"
        },

        "Custom Age Range": {
            "age_upon_outcome_in_weeks": {
                "$gte": 26,
                "$lte": 156
            }
        },

        "Combined Breed and Age Search": {
            "breed": "Labrador Retriever Mix",
            "age_upon_outcome_in_weeks": {
                "$gte": 26,
                "$lte": 156
            }
        },

        "Animal ID Lookup": {
            "animal_id": sample_record["animal_id"]
        }
    }


def benchmark_query(shelter, query_name, query):
    """Execute a query repeatedly and collect performance metrics."""

    execution_times = []
    server_execution_times = []

    # Warm-up execution before collecting measurements.
    warmup_records = list(shelter.collection.find(query))
    expected_count = len(warmup_records)

    del warmup_records

    for _ in range(BENCHMARK_RUNS):

        start_time = time.perf_counter()

        records = list(shelter.collection.find(query))

        elapsed_time = (
            time.perf_counter() - start_time
        ) * 1000

        execution_times.append(elapsed_time)

        if len(records) != expected_count:
            raise AssertionError(
                f"Inconsistent record count for {query_name}."
            )

        del records

    # Collect server-side execution statistics separately.
    execution_details = explain_query(shelter, query)
    for _ in range(BENCHMARK_RUNS):

        execution_details = explain_query(shelter, query)

        server_execution_times.append(
            execution_details["execution_time_ms"]
        )

        if execution_details["records_returned"] != expected_count:
            raise AssertionError(
                f"Execution plan count mismatch for {query_name}."
            )

    return {
        "query_name": query_name,
        "query": query,
        "records_returned": expected_count,

        "minimum_client_time_ms": round(
            min(execution_times), 3
        ),

        "median_client_time_ms": round(
            statistics.median(execution_times), 3
        ),

        "maximum_client_time_ms": round(
            max(execution_times), 3
        ),

        "median_server_time_ms": statistics.median(
            server_execution_times
        ),

        "documents_examined": execution_details[
            "documents_examined"
        ],

        "index_keys_examined": execution_details[
            "index_keys_examined"
        ],

        "query_stages": execution_details["query_stages"]
    }


def print_result(result):
    """Display benchmark results in a readable format."""

    print("\n" + "-" * 75)

    print("Query:", result["query_name"])

    print(
        "Records returned:",
        result["records_returned"]
    )

    print(
        "Documents examined:",
        result["documents_examined"]
    )

    print(
        "Index keys examined:",
        result["index_keys_examined"]
    )

    print(
        "Minimum client execution time:",
        f"{result['minimum_client_time_ms']:.3f} ms"
    )

    print(
        "Median client execution time:",
        f"{result['median_client_time_ms']:.3f} ms"
    )

    print(
        "Maximum client execution time:",
        f"{result['maximum_client_time_ms']:.3f} ms"
    )

    print(
        "Median server execution time:",
        f"{result['median_server_time_ms']:.3f} ms"
    )

    print(
        "Execution stages:",
        ", ".join(result["query_stages"])
    )


def save_results(report, benchmark_phase):
    """Save benchmark results for documentation and comparison."""

    RESULTS_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True
    )

    output_file = (
        RESULTS_DIRECTORY / f"{benchmark_phase}.json"
    )

    with output_file.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4,
            default=str
        )

    print("\nResults saved to:")
    print(output_file)


def run_benchmark():
    """Execute the complete database performance benchmark."""

    shelter = AnimalShelter()

    try:

        # Protect the original database from accidental use.
        if (
            shelter.db_name != "aac_capstone"
            or shelter.collection_name != "animals"
        ):
            raise RuntimeError(
                "Benchmark must use aac_capstone.animals."
            )

        document_count = shelter.collection.count_documents({})

        if document_count == 0:
            raise RuntimeError(
                "The development collection is empty."
            )

        indexes = shelter.collection.index_information()

        custom_indexes = [
            name for name in indexes
            if name != "_id_"
        ]

        benchmark_phase = (
            "after_indexing"
            if custom_indexes
            else "before_indexing"
        )

        print("=" * 75)
        print("GRAZIOSO SALVARE DATABASE PERFORMANCE BENCHMARK")
        print("=" * 75)

        print("Database:", shelter.db_name)
        print("Collection:", shelter.collection_name)
        print("Total documents:", document_count)
        print("Benchmark phase:", benchmark_phase)
        print("Executions per query:", BENCHMARK_RUNS)
        print("Existing indexes:", list(indexes.keys()))

        queries = build_benchmark_queries(shelter)

        # Reuse the original query definitions after indexing.
        # This ensures the animal ID lookup remains identical.
        if benchmark_phase == "after_indexing":

            baseline_file = (
                RESULTS_DIRECTORY / "before_indexing.json"
            )

            if not baseline_file.exists():
                raise RuntimeError(
                    "Baseline benchmark results were not found."
                )

            with baseline_file.open(
                "r",
                encoding="utf-8"
            ) as file:

                baseline = json.load(file)

            if baseline["document_count"] != document_count:
                raise RuntimeError(
                    "Document count differs from the baseline."
                )

            queries = {
                result["query_name"]: result["query"]
                for result in baseline["results"]
            }

        results = []

        for query_name, query in queries.items():

            result = benchmark_query(
                shelter,
                query_name,
                query
            )

            results.append(result)

            print_result(result)

        if benchmark_phase == "after_indexing":

            baseline_counts = {
                result["query_name"]: result["records_returned"]
                for result in baseline["results"]
            }

            for result in results:

                if (
                    result["records_returned"]
                    != baseline_counts[result["query_name"]]
                ):
                    raise AssertionError(
                        "Query results changed after indexing: "
                        + result["query_name"]
                    )

        report = {
            "database": shelter.db_name,
            "collection": shelter.collection_name,
            "document_count": document_count,
            "benchmark_phase": benchmark_phase,
            "executions_per_query": BENCHMARK_RUNS,
            "indexes": indexes,
            "results": results
        }

        save_results(report, benchmark_phase)

        print("\n" + "=" * 75)
        print("ALL DATABASE BENCHMARK VALIDATIONS PASSED")
        print("=" * 75)

    finally:
        shelter.close()


if __name__ == "__main__":
    run_benchmark()
