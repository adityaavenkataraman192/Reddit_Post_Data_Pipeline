from sentence_transformers import SentenceTransformer
from pymongo import MongoClient
import numpy as np
import faiss
import pickle

print("📡 Connecting to MongoDB...")
client = MongoClient("mongodb://localhost:27017/")
db = client["RedditDB"]
collection = db["posts"]

# Fetch posts
posts = list(collection.find({}, {"_id": 1, "title": 1, "selftext": 1}))
texts = [f"{p.get('title','')} {p.get('selftext','')}" for p in posts]
ids = [p["_id"] for p in posts]

print(f"🧩 Encoding {len(texts)} posts...")
model = SentenceTransformer('all-MiniLM-L6-v2')
embeddings = model.encode(texts, show_progress_bar=True)

# Build FAISS index
dim = embeddings.shape[1]
index = faiss.IndexFlatL2(dim)
index.add(np.array(embeddings).astype('float32'))

# Save index + mapping
faiss.write_index(index, "reddit_index.faiss")
with open("id_mapping.pkl", "wb") as f:
    pickle.dump(ids, f)

print("✅ Embeddings created & stored successfully!")
