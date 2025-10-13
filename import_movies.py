import json
import os
from pymongo import MongoClient, UpdateOne

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["movieDB"]
collection = db["movies"]

# Ensure a unique index on movie_id
collection.create_index("movie_id", unique=True)

# Path to folder containing all JSON files
data_folder = "all_imdb_movies"

# Loop through files and insert/update
for filename in os.listdir(data_folder):
    if filename.endswith(".json"):
        filepath = os.path.join(data_folder, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

            operations = []

            # If the file contains an array of movies
            if isinstance(data, list):
                for movie in data:
                    if "movie_id" in movie:
                        operations.append(
                            UpdateOne(
                                {"movie_id": movie["movie_id"]},
                                {"$set": movie},
                                upsert=True
                            )
                        )
            elif isinstance(data, dict):
                movie = data
                if "movie_id" in movie:
                    operations.append(
                        UpdateOne(
                            {"movie_id": movie["movie_id"]},
                            {"$set": movie},
                            upsert=True
                        )
                    )

            if operations:
                result = collection.bulk_write(operations, ordered=False)
                print(f"{filename}: inserted {result.upserted_count}, updated {result.modified_count}")

print("✅ All JSON files imported (duplicates prevented)!")
