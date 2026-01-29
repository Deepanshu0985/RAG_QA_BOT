import os
import json
import requests

CHUNK_DIR = "data/chunks"
OUTPUT_FILE = "data/embeddings.json"

OLLAMA_EMBED_URL = "http://localhost:11434/api/embeddings"
MODEL = "nomic-embed-text"
MAX_CHARS = 2000  # Conservative limit to avoid Ollama 500 errors

def get_embedding(text: str):
    # Truncate if too long for the model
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
        print(f"Response: {response.text[:500]}")
        raise

    data = response.json()
    embedding = data.get("embedding") or data.get("embeddings")

    if not embedding:
        raise RuntimeError(f"Empty embedding returned from Ollama: {data}")

    return embedding



def main():
    embeddings = []
    for filename in sorted(os.listdir(CHUNK_DIR)):
        if not filename.endswith(".txt"):
            continue
        filepath = os.path.join(CHUNK_DIR, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            text = f.read().strip()
        
        # Skip empty files
        if not text:
            print(f"Skipping empty file: {filename}")
            continue
            
        print(f"Processing: {filename} ({len(text)} chars)")
        embedding = get_embedding(text)
        embeddings.append({
            "text": text,
            "source": "spring-boot",
            "embedding": embedding
        })
    
    print(f"Total embeddings generated: {len(embeddings)}")
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(embeddings, f)
if __name__ == "__main__":
    main()
