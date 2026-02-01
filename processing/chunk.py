import os
import re

CLEAN_DIR = "data/cleaned"
CHUNK_DIR = "data/chunks"

# Optimized chunking parameters for technical documentation
MAX_WORDS = 600  # Larger chunks for better context
MIN_WORDS = 100  # Minimum chunk size to avoid fragments
OVERLAP_RATIO = 0.15  # 15% overlap for continuity

# Section headers pattern for semantic chunking
SECTION_PATTERN = re.compile(
    r'^(#{1,3}\s+|\d+\.\s+|Chapter\s+\d+|Section\s+\d+|[A-Z][^.!?]*:$)',
    re.MULTILINE
)

def split_into_paragraphs(text: str):
    """Split text into paragraphs, preserving section structure"""
    # Split by double newlines or section headers
    paragraphs = []
    current = []
    
    for line in text.split('\n'):
        line = line.strip()
        if not line:
            if current:
                paragraphs.append(' '.join(current))
                current = []
        elif SECTION_PATTERN.match(line):
            # Section header found - save current and start new
            if current:
                paragraphs.append(' '.join(current))
            current = [line]
        else:
            current.append(line)
    
    if current:
        paragraphs.append(' '.join(current))
    
    return [p for p in paragraphs if p.strip()]

def chunk_paragraphs(paragraphs, source_file=""):
    """Create semantic chunks with overlap"""
    chunks = []
    current_chunk = []
    current_word_count = 0
    
    for para in paragraphs:
        words = para.split()
        para_len = len(words)
        
        # Check if this paragraph is a section header
        is_header = bool(SECTION_PATTERN.match(para))
        
        # Start new chunk on section header if current chunk has content
        if is_header and current_word_count >= MIN_WORDS:
            chunk_text = " ".join(current_chunk)
            if chunk_text.strip():
                chunks.append(chunk_text)
            # Calculate overlap
            overlap_words = int(current_word_count * OVERLAP_RATIO)
            overlap_text = " ".join(current_chunk).split()[-overlap_words:] if overlap_words > 0 else []
            current_chunk = [" ".join(overlap_text)] if overlap_text else []
            current_chunk.append(para)
            current_word_count = len(overlap_text) + para_len
        elif current_word_count + para_len <= MAX_WORDS:
            current_chunk.append(para)
            current_word_count += para_len
        else:
            # Save current chunk if it meets minimum size
            if current_word_count >= MIN_WORDS:
                chunk_text = " ".join(current_chunk)
                if chunk_text.strip():
                    chunks.append(chunk_text)
                # Create overlap
                overlap_words = int(current_word_count * OVERLAP_RATIO)
                overlap_text = " ".join(current_chunk).split()[-overlap_words:] if overlap_words > 0 else []
                current_chunk = [" ".join(overlap_text)] if overlap_text else []
            current_chunk.append(para)
            current_word_count = len(" ".join(current_chunk).split())
    
    # Don't forget the last chunk
    if current_chunk:
        chunk_text = " ".join(current_chunk)
        if chunk_text.strip() and len(chunk_text.split()) >= MIN_WORDS // 2:
            chunks.append(chunk_text)
    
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
