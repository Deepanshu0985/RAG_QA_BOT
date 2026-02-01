import json
import numpy as np
import requests
import chromadb
import re

CHROMA_DIR = "data/chroma_db"

OLLAMA_EMBED_URL = "http://localhost:11434/api/embeddings"
OLLAMA_GEN_URL = "http://localhost:11434/api/generate"

EMBED_MODEL = "nomic-embed-text"
LLM_MODEL = "phi3:mini"

# Optimized retrieval parameters
TOP_K = 8  # Retrieve more candidates for better coverage
SIMILARITY_THRESHOLD = 0.3  # Filter out low-relevance results (lower distance = better)

# Technical abbreviations expansion for Spring Boot
ABBREVIATIONS = {
    "jpa": "JPA (Java Persistence API)",
    "jdbc": "JDBC (Java Database Connectivity)",
    "orm": "ORM (Object-Relational Mapping)",
    "aop": "AOP (Aspect-Oriented Programming)",
    "di": "DI (Dependency Injection)",
    "ioc": "IoC (Inversion of Control)",
    "mvc": "MVC (Model-View-Controller)",
    "rest": "REST (Representational State Transfer)",
    "api": "API (Application Programming Interface)",
    "dto": "DTO (Data Transfer Object)",
    "pojo": "POJO (Plain Old Java Object)",
    "ssl": "SSL (Secure Sockets Layer)",
    "tls": "TLS (Transport Layer Security)",
    "jwt": "JWT (JSON Web Token)",
    "oauth": "OAuth (Open Authorization)",
}

def enhance_query(question: str) -> str:
    """Expand abbreviations and enhance query for better retrieval"""
    enhanced = question.lower()
    
    # Expand known abbreviations
    for abbr, expansion in ABBREVIATIONS.items():
        pattern = r'\b' + abbr + r'\b'
        if re.search(pattern, enhanced, re.IGNORECASE):
            enhanced = re.sub(pattern, expansion, enhanced, flags=re.IGNORECASE)
    
    # Add Spring Boot context if not present
    if 'spring' not in enhanced.lower():
        enhanced = f"Spring Boot: {enhanced}"
    
    return enhanced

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
        timeout=120
    )
    response.raise_for_status()
    return response.json()["embedding"]

def retrieve_chunks(question: str):
    """Retrieve relevant chunks with query enhancement and filtering"""
    # Enhance query for better semantic matching
    enhanced_question = enhance_query(question)
    q_vector = embed_question(enhanced_question)
    
    # Retrieve more candidates than needed
    results = collection.query(
        query_embeddings=[q_vector],
        n_results=TOP_K,
        include=["documents", "metadatas", "distances"]
    )
    
    # Filter and rank by relevance
    chunks = []
    for i, doc in enumerate(results["documents"][0]):
        distance = results["distances"][0][i] if "distances" in results else 0
        
        # Filter by similarity threshold (Chroma uses L2 distance, lower = more similar)
        if distance <= SIMILARITY_THRESHOLD or len(chunks) < 4:  # Always keep at least 4
            chunks.append({
                "text": doc,
                "source": results["metadatas"][0][i].get("source", "unknown"),
                "relevance": 1 - (distance / 2)  # Normalize to 0-1 relevance score
            })
    
    # Sort by relevance (highest first)
    chunks.sort(key=lambda x: x.get("relevance", 0), reverse=True)
    
    # Return top results
    return chunks[:6]


def build_prompt(context_chunks, question):
    """Build an optimized prompt for accurate answers"""
    # Format context with relevance indicators
    context_parts = []
    for i, chunk in enumerate(context_chunks, 1):
        relevance = chunk.get('relevance', 0)
        relevance_indicator = "★★★" if relevance > 0.8 else "★★" if relevance > 0.6 else "★"
        context_parts.append(f"[Source {i}] {relevance_indicator}\n{chunk['text']}")
    
    context_text = "\n\n---\n\n".join(context_parts)

    prompt = f"""You are a Spring Boot expert assistant. Your task is to provide accurate, helpful answers based on the documentation provided.

INSTRUCTIONS:
1. Answer the question using ONLY the context provided below
2. Be specific and include relevant details, code examples, or configuration snippets when available
3. If the context contains partial information, provide what you can and note any gaps
4. If the answer is NOT in the context, say: "Based on the provided documentation, I couldn't find specific information about this topic."
5. Keep your answer concise but complete

CONTEXT FROM SPRING BOOT DOCUMENTATION:
{context_text}

QUESTION: {question}

ANSWER:"""
    return prompt

def generate_answer(prompt: str):
    response = requests.post(
        OLLAMA_GEN_URL,
        json={
            "model": LLM_MODEL,
            "prompt": prompt,
            "stream": False
        },
        timeout=180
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