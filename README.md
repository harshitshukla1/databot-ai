# DataBot AI - Intelligent Data Engineering Agent

An AI-powered data engineering assistant that uses LangGraph, RAG, and Groq LLM to help data engineers interact with databases, monitor pipelines, detect schema changes, and search documentation using natural language.

---

## Problem Statement

Data Engineers face these daily challenges:
- Writing repetitive SQL queries to check data
- Manually monitoring pipeline failures
- Tracking schema changes across tables
- Searching through documentation for answers
- No real-time alerting system

## Solution

DataBot AI solves all of these by providing an intelligent agent that:
- Answers data questions in plain English
- Monitors pipelines and alerts on failures
- Detects schema changes and sends approval requests
- Searches documentation using RAG (Retrieval Augmented Generation)

---

## Architecture

User Interfaces (Telegram Bot + Streamlit Dashboard)
        |
LangGraph Agent (AI Brain)
        |
  ------+------
  |     |     |
SQL   RAG   Schema
Tool  Tool  Tool
  |     |     |
Neon  Embed  MinIO
Postgres dings Lake
        |
    Groq LLM
  (llama-3.1)

---

## AI Concepts Used

1. Agentic AI - AI decides which tools to use (LangGraph agent with tool calling)
2. RAG - Retrieval Augmented Generation (Document embeddings + similarity search)
3. Tool Calling - AI invokes real functions (SQL, MinIO, Schema tools)
4. Embeddings - Text to vector conversion (sentence-transformers MiniLM)
5. Vector Search - Find similar documents (Cosine similarity)
6. Schema Evolution - Detect database changes (CSV vs DB comparison)
7. Human-in-Loop - Approval before changes (Telegram approval system)

---

## Tech Stack

- AI Agent: LangGraph + LangChain
- LLM: Groq (llama-3.1-8b-instant)
- Embeddings: sentence-transformers (MiniLM)
- Database: Neon PostgreSQL
- Data Lake: MinIO
- Dashboard: Streamlit
- Alerts: Telegram Bot API
- Language: Python 3.12

---

## Features

### 1. AI Chat Agent
Ask questions in plain English. Agent automatically writes and executes SQL.

Example:
- User: How many customers do we have?
- Bot: There are 10 customers.
- User: Who is our top customer by revenue?
- Bot: Top customer is Kavya Nair with revenue Rs 95000.

### 2. RAG Knowledge Base
- Upload documentation
- AI searches relevant docs to answer questions
- Embedding-based similarity search

### 3. Schema Copilot
- Upload new CSV with changed schema
- System detects new or modified columns
- Sends Telegram approval request
- Tracks schema change history

### 4. Pipeline Monitor
- Track pipeline success and failure rates
- Visual charts (pie, bar)
- Error message logging

### 5. Telegram Bot
- Chat with AI from Telegram
- Receive pipeline alerts
- Approve or reject schema changes

### 6. Streamlit Dashboard
- Interactive chat interface
- Data explorer with charts
- Pipeline monitoring
- Schema change viewer
- RAG document manager
- System architecture diagram

---

## Project Structure

databot-ai/
- main.py (Entry point)
- telegram_bot.py (Telegram bot)
- requirements.txt (Dependencies)
- src/
  - config.py (Configuration)
  - agents/graph.py (LangGraph Agent)
  - tools/sql_tool.py (SQL query tool)
  - tools/minio_tool.py (MinIO operations)
  - tools/schema_tool.py (Schema detection)
  - rag/knowledge_base.py (Document store and search)
  - rag/retriever.py (RAG retriever)
  - storage/postgres_client.py (Neon Postgres client)
  - storage/minio_client.py (MinIO client)
  - schema_copilot/detector.py (Schema change detector)
  - alerts/telegram_alerts.py (Telegram notifications)
- dashboard/app.py (Streamlit dashboard)
- database/schema.sql (Database tables)
- scripts/seed_data.py (Sample data)
- sample_data/customers_v2.csv (Test CSV)

---

## Setup Instructions

### Step 1: Clone Repository
git clone https://github.com/harshitshukla1/databot-ai.git
cd databot-ai

### Step 2: Install Dependencies
pip install -r requirements.txt

### Step 3: Start MinIO
docker run -d --name minio -p 9000:9000 -p 9001:9001 -e MINIO_ROOT_USER=minioadmin -e MINIO_ROOT_PASSWORD=minioadmin quay.io/minio/minio server /data --console-address :9001

### Step 4: Configure Environment
Create .env file with:
- GROK_API_KEY (from console.groq.com)
- DATABASE_URL (from neon.tech)
- MINIO_ENDPOINT, MINIO_ACCESS_KEY, MINIO_SECRET_KEY
- TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

### Step 5: Setup Database
Run database/schema.sql on your Neon Postgres

### Step 6: Seed Sample Data
python scripts/seed_data.py

### Step 7: Run Dashboard
streamlit run dashboard/app.py --server.port 8080

### Step 8: Run Telegram Bot
python telegram_bot.py

---

## Free Tier Services Used

- Groq (console.groq.com) - Free API calls
- Neon (neon.tech) - Free PostgreSQL
- Telegram (@BotFather) - Free bot
- MinIO (Docker) - Self-hosted free

---

## Author

Harshit Shukla
GitHub: https://github.com/harshitshukla1

---

## License

MIT License
