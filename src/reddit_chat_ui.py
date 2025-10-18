import streamlit as st
import faiss
import numpy as np
import pickle
import requests
import json
from sentence_transformers import SentenceTransformer
from pymongo import MongoClient

# Load models and data once
@st.cache_resource
def load_components():
    index = faiss.read_index("reddit_index.faiss")
    with open("id_mapping.pkl", "rb") as f:
        ids = pickle.load(f)
    model = SentenceTransformer("all-MiniLM-L6-v2")
    client = MongoClient("mongodb://localhost:27017/")
    db = client["RedditDB"]
    collection = db["posts"]
    return index, ids, model, collection

index, ids, model, collection = load_components()

# Helper functions
def retrieve_relevant_posts(query, k=5):
    query_vec = model.encode([query]).astype("float32")
    distances, indices = index.search(query_vec, k)
    results = []
    for i in indices[0]:
        post = collection.find_one({"_id": ids[i]})
        if post:
            text = (post.get("title", "") + "\n" + post.get("selftext", "")).strip()
            results.append(text)
    return results

def ask_ollama(prompt):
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

# Streamlit App (Chat Mode)
st.set_page_config(page_title="Reddit LLM Chat", page_icon="💬", layout="wide")

# Custom Styling
st.markdown("""
<style>
    .stApp {
        background-color: #0E1117;
        color: #EAEAEA;
    }
    .stChatMessage {
        background-color: #1E1E1E;
        border-radius: 10px;
        padding: 8px 12px;
        margin-bottom: 10px;
    }
    .user-msg {
        background-color: #004182;
        color: white;
        border-radius: 12px;
        padding: 10px;
        margin-left: 30%;
    }
    .bot-msg {
        background-color: #262730;
        border-radius: 12px;
        padding: 10px;
        margin-right: 30%;
    }
</style>
""", unsafe_allow_html=True)

st.title("Reddit AI Chatbot")


# Session state for messages
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "👋 Hey there! I’m your Reddit AI. Ask me about any topic from Reddit communities like Data Engineering, ML, or Data Science."}
    ]

# Display chat history
for message in st.session_state.messages:
    if message["role"] == "user":
        st.markdown(f"<div class='stChatMessage user-msg'>{message['content']}</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='stChatMessage bot-msg'>{message['content']}</div>", unsafe_allow_html=True)

# Chat input
if prompt := st.chat_input("Type your message here..."):
    # Show user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.markdown(f"<div class='stChatMessage user-msg'>{prompt}</div>", unsafe_allow_html=True)

    # Generate bot response
    with st.spinner("Thinking..."):
        response = chat_with_reddit(prompt)

    st.session_state.messages.append({"role": "assistant", "content": response})
    st.markdown(f"<div class='stChatMessage bot-msg'>{response}</div>", unsafe_allow_html=True)
