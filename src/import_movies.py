import json
import os
from pymongo import MongoClient, UpdateOne

# === CONFIG ===
MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "movieDB"
COLLECTION_NAME = "movies_raw"
DATA_FOLDER = "all_imdb_movies"

# === CONNECT TO MONGO ===
client = MongoClient(MONGO_URI)
db = client[DB_NAME]
collection = db[COLLECTION_NAME]

print(f"Connected to MongoDB at {MONGO_URI}, using DB '{DB_NAME}' and collection '{COLLECTION_NAME}'")

# === IMPORT LOOP ===
for filename in os.listdir(DATA_FOLDER):
    if filename.endswith(".json"):
        filepath = os.path.join(DATA_FOLDER, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)

                # Case 1: File contains a JSON array
                if isinstance(data, list):
                    ops = []
                    for doc in data:
                        # Use 'id' as the unique identifier if available
                        if "id" in doc:
                            ops.append(UpdateOne({"id": doc["id"]}, {"$set": doc}, upsert=True))
                        else:
                            ops.append(UpdateOne(doc, {"$set": doc}, upsert=True))
                    if ops:
                        collection.bulk_write(ops, ordered=False)

                # Case 2: File contains a nested object
                elif isinstance(data, dict):
                    edges = (
                        data.get("data", {})
                        .get("advancedTitleSearch", {})
                        .get("edges", [])
                    )

                    # Extract node-level data
                    if edges and isinstance(edges, list):
                        docs = [edge.get("node", edge) for edge in edges if isinstance(edge, dict)]
                        ops = []
                        for doc in docs:
                            if isinstance(doc, dict):
                                if "id" in doc:
                                    ops.append(UpdateOne({"id": doc["id"]}, {"$set": doc}, upsert=True))
                                else:
                                    ops.append(UpdateOne(doc, {"$set": doc}, upsert=True))
                        if ops:
                            collection.bulk_write(ops, ordered=False)
                    else:
                        # fallback: insert the entire dict as one doc
                        if "id" in data:
                            collection.update_one({"id": data["id"]}, {"$set": data}, upsert=True)
                        else:
                            collection.insert_one(data)

                print(f"[INFO] Imported or updated: {filename}")

            except Exception as e:
                print(f"[ERROR] Error processing {filename}: {e}")

print("[INFO] All JSON files have been ingested into MongoDB with duplicate protection!")
client.close()
