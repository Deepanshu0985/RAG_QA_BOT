import json
import chromadb
from chromadb.config import Settings

EMBEDDINGS_FILE = "data/embeddings.json"
CHROMA_DIR = "data/chroma_db"

def main():
    # Load embeddings
    with open(EMBEDDINGS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Initialize Chroma with persistent storage
    client = chromadb.PersistentClient(path=CHROMA_DIR)
    
    # Delete existing collection if it exists
    try:
        client.delete_collection("spring_boot_docs")
    except:
        pass
    
    # Create collection
    collection = client.create_collection(
        name="spring_boot_docs",
        metadata={"description": "Spring Boot documentation embeddings"}
    )

    # Prepare data for insertion
    ids = [f"doc_{i}" for i in range(len(data))]
    embeddings = [item["embedding"] for item in data]
    documents = [item["text"] for item in data]
    metadatas = [{"source": item.get("source", "spring-boot")} for item in data]

    # Add to collection
    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas
    )

    print(f"Stored {collection.count()} documents in Chroma")
    print(f"Persistent storage at: {CHROMA_DIR}")

if __name__ == "__main__":
    main()
