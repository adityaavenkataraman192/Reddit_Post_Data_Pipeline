# Reddit AI Chatbot — End-to-End Data Engineering Pipeline with FAISS, MongoDB & LLM Integration
  Turning unstructured Reddit discussions into contextual, queryable knowledge using an ETL + RAG (Retrieval-Augmented Generation) workflow.

## Project Overview


This project demonstrates a production-style Data Engineering pipeline combined with Generative AI capabilities.
It extracts community data from Reddit, processes and stores it in MongoDB, generates semantic vector embeddings with Sentence Transformers, and builds a FAISS-based similarity search index.

On top of this data layer, it integrates Ollama’s local LLM (Mistral / Llama 3) to enable natural-language Q&A through a custom-built Streamlit chat interface.
The result is an intelligent chatbot capable of summarizing, analyzing, and discussing Reddit content contextually — all locally, without external APIs.

 ## System Architecture

 ┌────────────┐       ┌──────────────┐       ┌────────────┐       ┌─────────────┐       ┌───────────────┐
 │ Reddit API │ ───▶  │ ETL Pipeline │ ───▶  │ MongoDB DB │ ───▶  │ FAISS Index │ ───▶  │ Ollama + LLM  │
 └────────────┘       └──────────────┘       └────────────┘       └─────────────┘       └───────────────┘
                                                                                                   │
                                                                                             Streamlit UI


This architecture unifies data ingestion, vector indexing, and LLM-driven retrieval, forming a complete RAG (Retrieval-Augmented Generation) stack.

## Core Components
Layer	Technology	Function
Extraction	PRAW (Python Reddit API Wrapper)	Fetches Reddit posts & metadata
Transformation	SentenceTransformer (MiniLM / Mistral)	Converts text into dense embeddings
Storage	MongoDB	Stores structured Reddit post data
Indexing	FAISS	Enables efficient semantic similarity search
Inference	Ollama (Llama 3 / Mistral)	Generates contextual responses using retrieved data
Interface	Streamlit	Provides interactive chat environment

## ETL Pipeline Design
Extract
Data sourced from targeted subreddits (r/dataengineering, r/MachineLearning, etc.)

Collected attributes: title, body, author, score, num_comments, created_utc, url, and category

Transform
Text cleaning and normalization

     Embedding generation:
        model = SentenceTransformer("all-MiniLM-L6-v2")
        embeddings = model.encode(texts)

Each document represented as a 384-dimensional semantic vector

Load
Data inserted into MongoDB (posts collection)
FAISS index constructed for vector search and persisted to disk


## Data Schema (MongoDB)
Field	Type	Description
_id	String	Unique Reddit post ID
subreddit	String	Source subreddit
category	String	Type of post (hot / new / top)
title	String	Reddit post title
body	String	Main content
score	Integer	Upvotes
num_comments	Integer	Number of comments
created_utc	Datetime	Creation timestamp
url	String	Reddit URL
author	String	Author username

## Retrieval-Augmented Generation (RAG) Logic

User enters a natural-language query.

The query is encoded into an embedding vector.

FAISS retrieves top-K semantically similar Reddit posts.

The retrieved context is appended to the prompt.

Ollama’s LLM (Mistral/Llama 3) generates an informed, context-aware response.

This design ensures factual, explainable output based on real Reddit data — not generic model hallucinations.

## User Interface

🔹The Streamlit front-end provides a modern chat experience with:

🔹Persistent conversation memory (st.session_state)

🔹Custom dark-themed styling

🔹Smooth message rendering for both user and AI

🔹Local execution — no external dependencies or costs

Run with:
streamlit run llm_chat/reddit_chat_ui_v2.py


## Project Highlights
🔹 End-to-End Data Engineering Implementation (ETL → Embedding → LLM)

🔹 Vector Database Integration using FAISS for scalable similarity search

🔹 Local LLM Deployment — secure, offline, and cost-free inference

🔹 Data-Driven Conversational AI built over real Reddit community knowledge

🔹 Reusable Modular Design for other text data sources (e.g., Twitter, News APIs)

## Key Learnings

Through this project, the following skills were applied and strengthened:

       🔹 Designing ETL pipelines for unstructured data ingestion
       🔹Implementing semantic search systems with FAISS
       🔹 Managing NoSQL databases for text-based data storage

Integrating open-source LLMs with retrieval workflows

Building interactive data-intelligent applications using Streamlit

## Future Roadmap

🔹Automate data refresh cycles with Airflow / Prefect

🔹Adopt LangChain or LlamaIndex for advanced RAG orchestration

🔹Integrate multi-domain subreddits for cross-topic analysis

🔹Extend interface with user feedback loops and analytics dashboards

🔹Deploy to Streamlit Cloud / Hugging Face Spaces

## Author

Adityaa Venkataraman

🎓 M.S. Data Science — University of Maryland, Baltimore County

💼 Data Analyst | Data Engineer | AI Practitioner

🔗 LinkedIn
 • GitHub

## Executive Summary

This project exemplifies how modern data engineering principles integrate with Generative AI systems to create end-to-end intelligent products.
It bridges the gap between raw community data and insightful, conversational analytics using open-source technologies — representing a scalable, explainable, and production-ready RAG framework.
