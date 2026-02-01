"""
ChromaDB Store for Organization PDFs
Separate collection for organization documents
"""
import json
import chromadb
from chromadb.config import Settings

ORG_EMBEDDINGS_FILE = "data/org_embeddings.json"
CHROMA_DIR = "data/chroma_db"
COLLECTION_NAME = "organization_docs"


def main():
    """Store organization embeddings in ChromaDB"""
    # Load embeddings
    try:
        with open(ORG_EMBEDDINGS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"Embeddings file not found: {ORG_EMBEDDINGS_FILE}")
        print("Please run embeddings/embed_org.py first.")
        return

    if not data:
        print("No embeddings found in the file.")
        return

    # Initialize Chroma with persistent storage
    client = chromadb.PersistentClient(path=CHROMA_DIR)
    
    # Delete existing collection if it exists
    try:
        client.delete_collection(COLLECTION_NAME)
        print(f"Deleted existing collection: {COLLECTION_NAME}")
    except:
        pass
    
    # Create collection
    collection = client.create_collection(
        name=COLLECTION_NAME,
        metadata={"description": "Organization PDF embeddings (brochures, courses, etc.)"}
    )

    # Prepare data for insertion
    ids = [f"org_doc_{i}" for i in range(len(data))]
    embeddings = [item["embedding"] for item in data]
    documents = [item["text"] for item in data]
    metadatas = [{"source": item.get("source", "organization")} for item in data]

    # Add to collection
    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas
    )

    print(f"Stored {collection.count()} documents in Chroma")
    print(f"Collection: {COLLECTION_NAME}")
    print(f"Persistent storage at: {CHROMA_DIR}")


if __name__ == "__main__":
    main()
