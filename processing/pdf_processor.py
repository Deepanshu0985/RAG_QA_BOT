"""
PDF Processor Module
Extracts text from PDF files and processes them for RAG pipeline
"""
import os
from typing import List, Dict
import fitz  # PyMuPDF

PDF_INPUT_DIR = "data/org_pdfs"
PDF_CLEANED_DIR = "data/org_cleaned"
PDF_CHUNKS_DIR = "data/org_chunks"

MAX_WORDS = 400
OVERLAP_WORDS = 80


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract text from a PDF file using PyMuPDF"""
    doc = fitz.open(pdf_path)
    text_parts = []
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text()
        if text.strip():
            text_parts.append(f"[Page {page_num + 1}]\n{text}")
    
    doc.close()
    return "\n\n".join(text_parts)


def clean_pdf_text(text: str) -> str:
    """Clean extracted PDF text"""
    # Remove excessive whitespace
    lines = text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        line = line.strip()
        if line:
            cleaned_lines.append(line)
    
    # Join with single newlines
    cleaned = '\n'.join(cleaned_lines)
    
    # Remove multiple consecutive newlines
    while '\n\n\n' in cleaned:
        cleaned = cleaned.replace('\n\n\n', '\n\n')
    
    return cleaned


def split_into_paragraphs(text: str) -> List[str]:
    """Split text into paragraphs"""
    return [p.strip() for p in text.split("\n") if p.strip()]


def chunk_paragraphs(paragraphs: List[str]) -> List[str]:
    """Chunk paragraphs with overlap"""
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
            if current_chunk:
                chunks.append(" ".join(current_chunk))
            
            # Create overlap
            overlap_words = " ".join(current_chunk).split()[-OVERLAP_WORDS:]
            current_chunk = [" ".join(overlap_words), para]
            current_word_count = len(overlap_words) + para_len
    
    if current_chunk:
        chunks.append(" ".join(current_chunk))
    
    return chunks


def process_pdf(pdf_path: str, source_name: str = None) -> List[Dict]:
    """Process a single PDF and return chunks with metadata"""
    if source_name is None:
        source_name = os.path.basename(pdf_path)
    
    # Extract text
    raw_text = extract_text_from_pdf(pdf_path)
    
    # Clean text
    cleaned_text = clean_pdf_text(raw_text)
    
    # Split and chunk
    paragraphs = split_into_paragraphs(cleaned_text)
    chunks = chunk_paragraphs(paragraphs)
    
    # Return with metadata
    return [{"text": chunk, "source": source_name} for chunk in chunks]


def process_all_pdfs() -> List[Dict]:
    """Process all PDFs in the input directory"""
    os.makedirs(PDF_INPUT_DIR, exist_ok=True)
    os.makedirs(PDF_CLEANED_DIR, exist_ok=True)
    os.makedirs(PDF_CHUNKS_DIR, exist_ok=True)
    
    all_chunks = []
    chunk_id = 0
    
    if not os.path.exists(PDF_INPUT_DIR):
        print(f"PDF input directory not found: {PDF_INPUT_DIR}")
        print("Please create the directory and add your PDF files.")
        return []
    
    pdf_files = [f for f in os.listdir(PDF_INPUT_DIR) if f.lower().endswith('.pdf')]
    
    if not pdf_files:
        print(f"No PDF files found in {PDF_INPUT_DIR}")
        return []
    
    for filename in pdf_files:
        pdf_path = os.path.join(PDF_INPUT_DIR, filename)
        print(f"Processing: {filename}")
        
        try:
            # Process PDF
            chunks = process_pdf(pdf_path, filename)
            
            # Save cleaned text
            cleaned_path = os.path.join(PDF_CLEANED_DIR, f"{filename}.txt")
            raw_text = extract_text_from_pdf(pdf_path)
            cleaned_text = clean_pdf_text(raw_text)
            with open(cleaned_path, "w", encoding="utf-8") as f:
                f.write(cleaned_text)
            
            # Save individual chunks
            for chunk in chunks:
                chunk_path = os.path.join(PDF_CHUNKS_DIR, f"org_chunk_{chunk_id}.txt")
                with open(chunk_path, "w", encoding="utf-8") as f:
                    f.write(chunk["text"])
                chunk_id += 1
            
            all_chunks.extend(chunks)
            print(f"  -> Created {len(chunks)} chunks")
            
        except Exception as e:
            print(f"  -> Error processing {filename}: {e}")
    
    print(f"\nTotal chunks created: {len(all_chunks)}")
    return all_chunks


if __name__ == "__main__":
    chunks = process_all_pdfs()
    print(f"\nProcessed {len(chunks)} total chunks from PDFs")
