import os
import logging

from pymongo import MongoClient
from pymongo.errors import PyMongoError


class AnimalShelter:
    """Manages MongoDB connections and animal shelter CRUD operations."""

    def __init__(self):
        # Database configuration
        self.host = os.getenv("MONGO_HOST", "localhost")
        self.port = int(os.getenv("MONGO_PORT", "27017"))
        self.db_name = os.getenv("MONGO_DB", "aac")
        self.collection_name = os.getenv(
            "MONGO_COLLECTION", "animals"
        )

        # Optional database authentication
        username = os.getenv("MONGO_USERNAME")
        password = os.getenv("MONGO_PASSWORD")
        auth_source = os.getenv("MONGO_AUTH_SOURCE", "admin")

        # Validate authentication configuration
        if bool(username) != bool(password):
            raise ValueError(
                "Both username and password must be provided."
            )

        # Initialize MongoDB connection
        if username and password:
            self.client = MongoClient(
                host=self.host,
                port=self.port,
                username=username,
                password=password,
                authSource=auth_source,
                serverSelectionTimeoutMS=5000
            )
        else:
            self.client = MongoClient(
                host=self.host,
                port=self.port,
                serverSelectionTimeoutMS=5000
            )

        # Verify database connection
        try:
            self.client.admin.command("ping")
            self.database = self.client[self.db_name]
            self.collection = self.database[self.collection_name]

            logging.info("MongoDB connection successful.")

        except PyMongoError:
            logging.error("MongoDB connection failed.")
            self.client.close()
            raise

    def create(self, data):
        """Insert a new animal record."""

        if not isinstance(data, dict) or not data:
            raise ValueError("Data must be a nonempty dictionary.")

        try:
            result = self.collection.insert_one(data)
            return result.acknowledged

        except PyMongoError:
            logging.error("Create operation failed.")
            raise

    def read(self, query):
        """Retrieve animal records matching the query."""

        # Validate query input
        if not isinstance(query, dict):
            raise ValueError("Query must be a dictionary.")

        try:
            # Retrieve matching animal records
            results = self.collection.find(query)
            return list(results)

        except PyMongoError:
            logging.error("Read operation failed.")
            raise

    def update(self, query, new_values):
        """Update existing animal records."""

        if not isinstance(query, dict) or not query:
            raise ValueError("Query must be a nonempty dictionary.")

        if not isinstance(new_values, dict) or not new_values:
            raise ValueError("New values must be a nonempty dictionary.")

        try:
            result = self.collection.update_many(
                query,
                {"$set": new_values}
            )
            return result.modified_count

        except PyMongoError:
            logging.error("Update operation failed.")
            raise

    def delete(self, query):
        """Delete animal records matching the query."""

        if not isinstance(query, dict) or not query:
            raise ValueError("Query must be a nonempty dictionary.")

        try:
            result = self.collection.delete_many(query)
            return result.deleted_count

        except PyMongoError:
            logging.error("Delete operation failed.")
            raise

    def close(self):
        """Close the MongoDB connection."""
        self.client.close()
        logging.info("MongoDB connection closed.")