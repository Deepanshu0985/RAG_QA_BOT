import os

CLEAN_DIR = "data/cleaned"
CHUNK_DIR = "data/chunks"

MAX_WORDS = 400
OVERLAP_WORDS = 80

def split_into_paragraphs(text: str):
    return [p.strip() for p in text.split("\n") if p.strip()]

def chunk_paragraphs(paragraphs):
    chunks = []
    current_chunk = []
    current_word_count = 0
    for para in paragraphs:
        words = para.split()
        para_len = len(words)
        if current_word_count + para_len <= MAX_WORDS:
            current_chunk.append(para)
            current_word_count += para_len
        else:
            # Save the current chunk
            chunks.append(" ".join(current_chunk))
            # Create overlap
            overlap_words = " ".join(current_chunk).split()[-OVERLAP_WORDS:]
            current_chunk = [" ".join(overlap_words), para]
            current_word_count = len(overlap_words) + para_len
    if current_chunk:
        chunks.append(" ".join(current_chunk))
    return chunks

def main():
    os.makedirs(CHUNK_DIR, exist_ok=True)
    chunk_id = 0
    for filename in os.listdir(CLEAN_DIR):
        if not filename.endswith(".txt"):
            continue
        with open(os.path.join(CLEAN_DIR, filename), "r", encoding="utf-8") as f:
            text = f.read()
        paragraphs = split_into_paragraphs(text)
        chunks = chunk_paragraphs(paragraphs)
        for chunk in chunks:
            chunk_path = os.path.join(CHUNK_DIR, f"chunk_{chunk_id}.txt")
            with open(chunk_path, "w", encoding="utf-8") as f:
                f.write(chunk)
            chunk_id += 1

if __name__ == "__main__":
    main()
