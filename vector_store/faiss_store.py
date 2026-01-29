import json
import faiss
import numpy as np
import os
EMBEDDINGS_FILE = "data/embeddings.json"
INDEX_FILE = "data/faiss.index"

with open(EMBEDDINGS_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)
    
vectors = np.array(
    [item["embedding"] for item in data],
    dtype="float32"
)

dimension = vectors.shape[1]
index = faiss.IndexFlatL2(dimension)
index.add(vectors)
faiss.write_index(index, INDEX_FILE)
def main():
    with open(EMBEDDINGS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    vectors = np.array(
        [item["embedding"] for item in data],
        dtype="float32"
    )

    dimension = vectors.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(vectors)

    faiss.write_index(index, INDEX_FILE)
    print(f"Stored {index.ntotal} vectors in FAISS index")

if __name__ == "__main__":
    main()
