import json
import numpy as np
import requests
import chromadb

CHROMA_DIR = "data/chroma_db"

OLLAMA_EMBED_URL = "http://localhost:11434/api/embeddings"
OLLAMA_GEN_URL = "http://localhost:11434/api/generate"

EMBED_MODEL = "nomic-embed-text"
LLM_MODEL = "phi3:mini"

TOP_K = 4

# Initialize Chroma client and collection
client = chromadb.PersistentClient(path=CHROMA_DIR)
collection = client.get_collection("spring_boot_docs")

def embed_question(question: str):
    response = requests.post(
        OLLAMA_EMBED_URL,
        json={
            "model": EMBED_MODEL,
            "prompt": question
        },
        timeout=30
    )
    response.raise_for_status()
    return response.json()["embedding"]

def retrieve_chunks(question: str):
    q_vector = embed_question(question)
    
    results = collection.query(
        query_embeddings=[q_vector],
        n_results=TOP_K
    )
    
    # Return documents with metadata
    chunks = []
    for i, doc in enumerate(results["documents"][0]):
        chunks.append({
            "text": doc,
            "source": results["metadatas"][0][i].get("source", "unknown")
        })
    return chunks


def build_prompt(context_chunks, question):
    context_text = "\n\n".join(
        chunk["text"] for chunk in context_chunks
    )

    prompt = f"""
You are a Spring Boot documentation assistant.

Answer the question ONLY using the context below.
If the answer is not present in the context, say:
"I don't know based on the provided documentation."

Context:
{context_text}

Question:
{question}

Answer:
"""
    return prompt

def generate_answer(prompt: str):
    response = requests.post(
        OLLAMA_GEN_URL,
        json={
            "model": LLM_MODEL,
            "prompt": prompt,
            "stream": False
        },
        timeout=60
    )
    response.raise_for_status()
    return response.json()["response"]

def ask(question: str):
    chunks = retrieve_chunks(question)
    prompt = build_prompt(chunks, question)
    return generate_answer(prompt)

if __name__ == "__main__":
    question = "What is Spring Boot?"
    print(f"Question: {question}\n")
    answer = ask(question)
    print(f"Answer: {answer}")