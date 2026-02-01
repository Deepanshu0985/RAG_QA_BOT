"""
Embedding generator for Organization PDFs
Creates embeddings and stores them separately from Spring docs
"""
import os
import json
import requests
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from processing.pdf_processor import process_all_pdfs

ORG_CHUNK_DIR = "data/org_chunks"
ORG_EMBEDDINGS_FILE = "data/org_embeddings.json"

OLLAMA_EMBED_URL = "http://localhost:11434/api/embeddings"
MODEL = "nomic-embed-text"
MAX_CHARS = 2000


def get_embedding(text: str):
    """Get embedding for text using Ollama"""
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS]
    
    try:
        response = requests.post(
            OLLAMA_EMBED_URL,
            headers={"Content-Type": "application/json"},
            json={
                "model": MODEL,
                "prompt": text
            },
            timeout=120
        )
        response.raise_for_status()
    except requests.exceptions.HTTPError as e:
        print(f"HTTP Error: {e}")
        raise

    data = response.json()
    embedding = data.get("embedding") or data.get("embeddings")

    if not embedding:
        raise RuntimeError(f"Empty embedding returned from Ollama: {data}")

    return embedding


def embed_chunks_from_directory():
    """Embed chunks from the org chunks directory"""
    embeddings = []
    
    if not os.path.exists(ORG_CHUNK_DIR):
        print(f"Chunk directory not found: {ORG_CHUNK_DIR}")
        print("Please run the PDF processor first.")
        return []
    
    chunk_files = sorted([f for f in os.listdir(ORG_CHUNK_DIR) if f.endswith('.txt')])
    
    if not chunk_files:
        print(f"No chunk files found in {ORG_CHUNK_DIR}")
        return []
    
    for i, filename in enumerate(chunk_files):
        filepath = os.path.join(ORG_CHUNK_DIR, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            text = f.read().strip()
        
        if not text:
            continue
        
        print(f"Embedding chunk {i + 1}/{len(chunk_files)}: {filename}")
        
        try:
            embedding = get_embedding(text)
            embeddings.append({
                "text": text,
                "embedding": embedding,
                "source": "organization"
            })
        except Exception as e:
            print(f"Error embedding {filename}: {e}")
    
    return embeddings


def embed_from_processed_chunks(chunks):
    """Embed chunks that were returned from PDF processor"""
    embeddings = []
    
    for i, chunk in enumerate(chunks):
        print(f"Embedding chunk {i + 1}/{len(chunks)}")
        
        try:
            embedding = get_embedding(chunk["text"])
            embeddings.append({
                "text": chunk["text"],
                "embedding": embedding,
                "source": chunk["source"]
            })
        except Exception as e:
            print(f"Error embedding chunk {i}: {e}")
    
    return embeddings


def save_embeddings(embeddings):
    """Save embeddings to JSON file"""
    os.makedirs(os.path.dirname(ORG_EMBEDDINGS_FILE), exist_ok=True)
    
    with open(ORG_EMBEDDINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(embeddings, f, ensure_ascii=False, indent=2)
    
    print(f"Saved {len(embeddings)} embeddings to {ORG_EMBEDDINGS_FILE}")


def main():
    """Process PDFs, create embeddings, and save"""
    print("=" * 50)
    print("Organization PDF Embedding Pipeline")
    print("=" * 50)
    
    # Step 1: Process PDFs
    print("\n[Step 1] Processing PDFs...")
    chunks = process_all_pdfs()
    
    if not chunks:
        print("\nNo chunks to embed. Please add PDFs to data/org_pdfs/")
        return
    
    # Step 2: Create embeddings
    print("\n[Step 2] Creating embeddings...")
    embeddings = embed_from_processed_chunks(chunks)
    
    # Step 3: Save embeddings
    print("\n[Step 3] Saving embeddings...")
    save_embeddings(embeddings)
    
    print("\n" + "=" * 50)
    print("Pipeline complete!")
    print(f"Total embeddings: {len(embeddings)}")
    print("=" * 50)


if __name__ == "__main__":
    main()
