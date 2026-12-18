"""
Grazioso Salvare Animal Rescue Dashboard
CS-499 Computer Science Capstone
Enhancement Three: Databases

Provides database-side analytics using MongoDB
aggregation pipelines.

Author: Annie Carolina Rosario Pena
"""

import logging

from pymongo.errors import PyMongoError

from database import AnimalShelter
from rescue_service import RescueService


class AnalyticsService:
    """Provides MongoDB aggregation-based animal shelter analytics."""

    def __init__(self, shelter: AnimalShelter):
        """Initialize the analytics service."""

        self.shelter = shelter
        self.rescue_service = RescueService(shelter)

    @staticmethod
    def validate_query(query):
        """Validate the optional aggregation filter."""

        if query is None:
            return {}

        if not isinstance(query, dict):
            raise ValueError(
                "Analytics query must be a dictionary."
            )

        return query.copy()

    def execute_pipeline(self, pipeline):
        """Execute a MongoDB aggregation pipeline."""

        if not isinstance(pipeline, list) or not pipeline:
            raise ValueError(
                "Pipeline must be a nonempty list."
            )

        try:
            results = list(
                self.shelter.collection.aggregate(pipeline)
            )

            logging.info(
                "Aggregation completed successfully."
            )

            return results

        except PyMongoError:
            logging.error(
                "MongoDB aggregation operation failed."
            )
            raise

    def get_animal_type_distribution(self, query=None):
        """Calculate the distribution of animal types."""

        query = self.validate_query(query)

        pipeline = [
            {
                "$match": query
            },
            {
                "$group": {
                    "_id": {
                        "$ifNull": [
                            "$animal_type",
                            "Unknown"
                        ]
                    },
                    "count": {
                        "$sum": 1
                    }
                }
            },
            {
                "$sort": {
                    "count": -1,
                    "_id": 1
                }
            },
            {
                "$project": {
                    "_id": 0,
                    "animal_type": "$_id",
                    "count": 1
                }
            }
        ]

        return self.execute_pipeline(pipeline)

    def get_breed_distribution(self, query=None):
        """Calculate the distribution of animal breeds."""

        query = self.validate_query(query)

        pipeline = [
            {
                "$match": query
            },
            {
                "$group": {
                    "_id": {
                        "$ifNull": [
                            "$breed",
                            "Unknown"
                        ]
                    },
                    "count": {
                        "$sum": 1
                    }
                }
            },
            {
                "$sort": {
                    "count": -1,
                    "_id": 1
                }
            },
            {
                "$project": {
                    "_id": 0,
                    "breed": "$_id",
                    "count": 1
                }
            }
        ]

        return self.execute_pipeline(pipeline)

    def get_outcome_distribution(self, query=None):
        """Calculate shelter outcome statistics."""

        query = self.validate_query(query)

        pipeline = [
            {
                "$match": query
            },
            {
                "$group": {
                    "_id": {
                        "$ifNull": [
                            "$outcome_type",
                            "Unknown"
                        ]
                    },
                    "count": {
                        "$sum": 1
                    }
                }
            },
            {
                "$sort": {
                    "count": -1,
                    "_id": 1
                }
            },
            {
                "$project": {
                    "_id": 0,
                    "outcome_type": "$_id",
                    "count": 1
                }
            }
        ]

        return self.execute_pipeline(pipeline)

    def get_age_statistics(self, query=None):
        """Calculate statistics for valid numeric animal ages."""

        query = self.validate_query(query)

        pipeline = [
            {
                "$match": {
                    "$and": [
                        query,
                        {
                            "age_upon_outcome_in_weeks": {
                                "$type": "number",
                                "$gte": 0
                            }
                        }
                    ]
                }
            },
            {
                "$group": {
                    "_id": None,
                    "average_age_weeks": {
                        "$avg": "$age_upon_outcome_in_weeks"
                    },
                    "minimum_age_weeks": {
                        "$min": "$age_upon_outcome_in_weeks"
                    },
                    "maximum_age_weeks": {
                        "$max": "$age_upon_outcome_in_weeks"
                    },
                    "valid_age_records": {
                        "$sum": 1
                    }
                }
            },
            {
                "$project": {
                    "_id": 0,
                    "average_age_weeks": {
                        "$round": [
                            "$average_age_weeks",
                            2
                        ]
                    },
                    "minimum_age_weeks": 1,
                    "maximum_age_weeks": 1,
                    "valid_age_records": 1
                }
            }
        ]

        results = self.execute_pipeline(pipeline)

        if not results:
            return {
                "average_age_weeks": None,
                "minimum_age_weeks": None,
                "maximum_age_weeks": None,
                "valid_age_records": 0
            }

        return results[0]

    def get_rescue_category_statistics(self, category):
        """Calculate statistics for a specific rescue category."""

        if category not in (
            self.rescue_service.get_rescue_categories()
        ):
            raise ValueError(
                "Invalid rescue category for analytics."
            )

        query = self.rescue_service.build_rescue_query(
            category
        )

        pipeline = [
            {
                "$match": query
            },
            {
                "$group": {
                    "_id": None,
                    "candidate_count": {
                        "$sum": 1
                    },
                    "average_age_weeks": {
                        "$avg": "$age_upon_outcome_in_weeks"
                    },
                    "minimum_age_weeks": {
                        "$min": "$age_upon_outcome_in_weeks"
                    },
                    "maximum_age_weeks": {
                        "$max": "$age_upon_outcome_in_weeks"
                    },
                    "matching_breeds": {
                        "$addToSet": "$breed"
                    }
                }
            },
            {
                "$project": {
                    "_id": 0,
                    "candidate_count": 1,
                    "average_age_weeks": {
                        "$round": [
                            "$average_age_weeks",
                            2
                        ]
                    },
                    "minimum_age_weeks": 1,
                    "maximum_age_weeks": 1,
                    "matching_breeds": 1,
                    "unique_breed_count": {
                        "$size": "$matching_breeds"
                    }
                }
            }
        ]

        results = self.execute_pipeline(pipeline)

        if not results:
            return {
                "category": category,
                "candidate_count": 0,
                "average_age_weeks": None,
                "minimum_age_weeks": None,
                "maximum_age_weeks": None,
                "matching_breeds": [],
                "unique_breed_count": 0
            }

        statistics = results[0]
        statistics["category"] = category

        statistics["matching_breeds"] = sorted(
            statistics["matching_breeds"]
        )

        return statistics

    def get_all_rescue_statistics(self):
        """Retrieve statistics for all rescue categories."""

        return [
            self.get_rescue_category_statistics(category)
            for category in
            self.rescue_service.get_rescue_categories()
        ]

    def get_dashboard_summary(self, query=None):
        """Generate a consolidated database analytics summary."""

        query = self.validate_query(query)

        return {
            "total_records": (
                self.shelter.collection.count_documents(
                    query
                )
            ),
            "animal_type_distribution": (
                self.get_animal_type_distribution(query)
            ),
            "breed_distribution": (
                self.get_breed_distribution(query)
            ),
            "outcome_distribution": (
                self.get_outcome_distribution(query)
            ),
            "age_statistics": (
                self.get_age_statistics(query)
            )
        }