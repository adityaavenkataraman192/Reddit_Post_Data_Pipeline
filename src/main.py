"""
MAIN PIPELINE: Reddit → MongoDB → Embeddings → LLM
Author: Adityaa
"""

import os
import requests
import json
import numpy as np
import pickle
import faiss
from datetime import datetime
from pymongo import MongoClient
from sentence_transformers import SentenceTransformer
import praw
from dotenv import load_dotenv

# Loading the  environment variables details
load_dotenv(dotenv_path=r"C:\Users\MY PC\OneDrive\Desktop\Reddit_Stream\.env")

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
USER_AGENT = os.getenv("USER_AGENT")

#  Reddit + Mongo setup
reddit = praw.Reddit(
    client_id=CLIENT_ID,
    client_secret=CLIENT_SECRET,
    user_agent=USER_AGENT
)

mongo_client = MongoClient(MONGO_URI)
db = mongo_client["RedditDB"]
collection = db["posts"]

# Extract → Transform → Load
SUBREDDITS = ["dataengineering", "dataScience", "dataanalysis", "machinelearning"]
CATEGORIES = ["hot", "new", "top"]

print("Fetching latest Reddit posts...")

count = 0
for sub in SUBREDDITS:
    subreddit = reddit.subreddit(sub)
    for cat in CATEGORIES:
        for post in getattr(subreddit, cat)(limit=100):
            doc = {
                "_id": post.id,
                "subreddit": sub,
                "category": cat,
                "title": post.title,
                "selftext": post.selftext,
                "score": post.score,
                "num_comments": post.num_comments,
                "created_utc": datetime.utcfromtimestamp(post.created_utc),
                "url": post.url,
                "upvote_ratio": getattr(post, "upvote_ratio", 0),
                "author": str(post.author) if post.author else None,
                "fetched_at": datetime.utcnow()
            }
            collection.update_one({"_id": post.id}, {"$set": doc}, upsert=True)
            count += 1

print(f"✅ ETL complete: {count} posts upserted into MongoDB.")

#  Generating the  Sentence Embeddings
print("Generating sentence embeddings...")

posts = list(collection.find({}, {"_id": 1, "title": 1, "selftext": 1}))
texts = [f"{p.get('title','')} {p.get('selftext','')}" for p in posts]
ids = [p["_id"] for p in posts]

model = SentenceTransformer('all-MiniLM-L6-v2')
embeddings = model.encode(texts, show_progress_bar=True)

dim = embeddings.shape[1]
index = faiss.IndexFlatL2(dim)
index.add(np.array(embeddings).astype('float32'))

faiss.write_index(index, "reddit_index.faiss")
with open("id_mapping.pkl", "wb") as f:
    pickle.dump(ids, f)

print(f"✅ FAISS index updated with {len(texts)} posts.")

# Verifying  Ollama LLM
try:
    test_prompt = "Summarize what Reddit users are discussing about Airflow vs dbt."
    print("Testing Llama3 response...")
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={"model": "llama3", "prompt": test_prompt},
        stream=True
    )
    text = ""
    for line in response.iter_lines():
        if line:
            try:
                obj = json.loads(line.decode("utf-8"))
                if "response" in obj:
                    text += obj["response"]
            except json.JSONDecodeError:
                continue
    print("\n Llama3 Response:\n", text[:500], "...")
except Exception as e:
    print("⚠️ Ollama not responding. Run 'ollama serve' first.")
    print("Error:", e)

print("\n Pipeline Completed Successfully!")
