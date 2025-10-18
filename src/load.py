from pymongo import MongoClient

def get_mongo_connection(uri="mongodb://localhost:27017/"):
    """
    Create a connection to MongoDB.
    """
    client = MongoClient(uri, serverSelectionTimeoutMS=5000)
    print("✅ Connected to MongoDB successfully!")
    return client


def upsert_many(data_batch, db_name="RedditDB", collection_name="posts"):
    """
    Insert or update (upsert) Reddit post documents into MongoDB.
    """
    if not data_batch:
        print("⚠️ No data to insert.")
        return

    client = get_mongo_connection()
    db = client[db_name]
    collection = db[collection_name]

    count = 0
    for doc in data_batch:
        if doc:
            collection.update_one({"_id": doc["_id"]}, {"$set": doc}, upsert=True)
            count += 1

    print(f"✅ Upserted {count} documents into {collection_name} collection.")
