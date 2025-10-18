import faiss
import numpy as np
import pickle
import requests
import json
from sentence_transformers import SentenceTransformer
from pymongo import MongoClient

# --- Load Vector Index ---
index = faiss.read_index("reddit_index.faiss")
with open("id_mapping.pkl", "rb") as f:
    ids = pickle.load(f)

# --- Connect MongoDB ---
client = MongoClient("mongodb://localhost:27017/")
db = client["RedditDB"]
collection = db["posts"]

# --- Load Embedding Model ---
model = SentenceTransformer('all-MiniLM-L6-v2')

def retrieve_relevant_posts(query, k=5):
    """Find top-k Reddit posts semantically similar to query."""
    query_vec = model.encode([query]).astype('float32')
    distances, indices = index.search(query_vec, k)
    results = []
    for i in indices[0]:
        post = collection.find_one({"_id": ids[i]})
        if post:
            text = (post.get("title","") + "\n" + post.get("selftext","")).strip()
            results.append(text)
    return results

def ask_ollama(prompt):
    """Send prompt to local Ollama Llama3 model."""
    url = "http://localhost:11434/api/generate"
    data = {"model": "mistral", "prompt": prompt}
    with requests.post(url, json=data, stream=True) as response:
        result = ""
        for line in response.iter_lines():
            if line:
                try:
                    obj = json.loads(line.decode("utf-8"))
                    if "response" in obj:
                        result += obj["response"]
                except json.JSONDecodeError:
                    continue
        return result.strip()

def chat_with_reddit(query):
    docs = retrieve_relevant_posts(query)
    context = "\n\n".join(docs)
    prompt = f"Use these Reddit posts to answer:\n\n{context}\n\nQuestion: {query}"
    return ask_ollama(prompt)

# --- Example Query ---
print("💬 Ask me something about data engineering!")
print(chat_with_reddit("What are people saying about Apache Airflow vs dbt?"))
