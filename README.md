# Spring Boot Documentation RAG Bot

A Retrieval-Augmented Generation (RAG) API that answers questions using Spring Boot documentation as the knowledge base.

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Crawler   │ ──▶ │  Processor  │ ──▶ │  Embeddings │
│ (Spring.io) │     │ (Clean/Chunk)│     │  (Ollama)   │
└─────────────┘     └─────────────┘     └─────────────┘
                                               │
                                               ▼
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  FastAPI    │ ◀── │   RAG QA    │ ◀── │   ChromaDB  │
│  Endpoint   │     │  (Retrieve  │     │ Vector Store│
└─────────────┘     │  + Generate)│     └─────────────┘
                    └─────────────┘
```

## Tech Stack

- **LLM**: Ollama (phi3:mini)
- **Embeddings**: nomic-embed-text (via Ollama)
- **Vector Store**: ChromaDB
- **API**: FastAPI
- **Data Source**: Spring Boot Official Documentation

## Project Structure

```
RAG_project/
├── api/
│   └── main.py              # FastAPI endpoints
├── crawler/
│   └── spring_boot.py       # Web scraper for Spring docs
├── processing/
│   ├── clean.py             # Text cleaning
│   └── chunk.py             # Text chunking
├── embeddings/
│   └── embed.py             # Generate embeddings via Ollama
├── vector_store/
│   ├── faiss_store.py       # FAISS index (alternative)
│   └── chroma_store.py      # ChromaDB store
├── rag/
│   └── qa.py                # RAG pipeline (retrieve + generate)
├── data/
│   ├── raw/                 # Raw crawled HTML
│   ├── cleaned/             # Cleaned text
│   ├── chunks/              # Text chunks
│   ├── embeddings.json      # Embeddings cache
│   └── chroma_db/           # ChromaDB persistent storage
└── requirements.txt
```

## Prerequisites

1. **Python 3.10+**
2. **Ollama** installed and running:
   ```bash
   # Install Ollama (macOS)
   brew install ollama
   
   # Start Ollama server
   ollama serve
   ```
3. **Required Models**:
   ```bash
   ollama pull nomic-embed-text
   ollama pull phi3:mini
   ```

## Installation

```bash
# Clone the repository
git clone <repo-url>
cd RAG_project

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Setup Pipeline

Run these steps in order to build the knowledge base:

```bash
# 1. Crawl Spring Boot documentation
python crawler/spring_boot.py

# 2. Clean the raw HTML
python processing/clean.py

# 3. Chunk the text
python processing/chunk.py

# 4. Generate embeddings
python embeddings/embed.py

# 5. Build vector store
python vector_store/chroma_store.py
```

## Running the API

```bash
# Start the FastAPI server
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

API will be available at: `http://localhost:8000`

## API Endpoints

### Health Check
```bash
GET /health
```

**Response:**
```json
{"status": "ok"}
```

### Ask Question
```bash
GET /ask?q=<your-question>
```

**Parameters:**
- `q` (required): Question about Spring Boot (min 5 characters)

**Example:**
```bash
curl "http://localhost:8000/ask?q=What%20is%20Spring%20Boot?"
```

**Response:**
```json
{
  "question": "What is Spring Boot?",
  "answer": "Spring Boot is a framework that simplifies the creation of stand-alone, production-grade Spring applications..."
}
```

## Testing with curl

```bash
# Health check
curl http://localhost:8000/health

# Ask a question
curl "http://localhost:8000/ask?q=How%20to%20configure%20Spring%20Boot%20logging?"

# Another example
curl "http://localhost:8000/ask?q=What%20is%20Spring%20Boot%20Actuator?"
```

## Testing with Postman

1. **Health Check**
   - Method: `GET`
   - URL: `http://localhost:8000/health`

2. **Ask Question**
   - Method: `GET`
   - URL: `http://localhost:8000/ask`
   - Query Params: `q` = `What is Spring Boot?`

## API Documentation

FastAPI auto-generates interactive documentation:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## How It Works

1. **Crawling**: Scrapes Spring Boot documentation from spring.io
2. **Processing**: Cleans HTML and chunks text into manageable pieces
3. **Embedding**: Converts text chunks to vectors using `nomic-embed-text`
4. **Indexing**: Stores vectors in ChromaDB for fast similarity search
5. **Retrieval**: Finds top-k relevant chunks for user questions
6. **Generation**: Uses `phi3:mini` LLM to generate answers grounded in retrieved context

## License

MIT
