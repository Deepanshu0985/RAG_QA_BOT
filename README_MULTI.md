# Multi-Source RAG Project

This project supports **two separate data sources**:
1. **Spring Boot Documentation** - Web-crawled Spring Boot docs
2. **Organization PDFs** - Your organization's brochures, course info, etc.

## Project Structure

```
RAG_project/
├── app.py                    # Original Spring Boot only app
├── app_multi.py              # NEW: Multi-source app (Spring + Org PDFs)
├── data/
│   ├── org_pdfs/             # PUT YOUR PDFs HERE
│   ├── org_cleaned/          # Cleaned PDF text (auto-generated)
│   ├── org_chunks/           # PDF chunks (auto-generated)
│   ├── org_embeddings.json   # PDF embeddings (auto-generated)
│   ├── chroma_db/            # Vector store (both collections)
│   └── ...                   # Spring Boot data
├── processing/
│   ├── pdf_processor.py      # NEW: PDF extraction & chunking
│   └── ...
├── embeddings/
│   ├── embed_org.py          # NEW: Generate embeddings for PDFs
│   └── ...
├── vector_store/
│   ├── chroma_store_org.py   # NEW: Store org embeddings in ChromaDB
│   └── ...
└── rag/
    ├── qa.py                 # Original Spring-only QA
    └── qa_multi.py           # NEW: Multi-source QA
```

## Quick Setup for Organization PDFs

### Step 1: Add Your PDFs
Place your PDF files in the `data/org_pdfs/` folder:
```bash
cp /path/to/your/brochure.pdf data/org_pdfs/
cp /path/to/your/courses.pdf data/org_pdfs/
```

### Step 2: Install Dependencies
```bash
pip install PyMuPDF  # For PDF processing
```

### Step 3: Run the Pipeline
This single command processes PDFs, creates embeddings, and stores them:
```bash
python embeddings/embed_org.py
```

### Step 4: Store in Vector Database
```bash
python vector_store/chroma_store_org.py
```

### Step 5: Run the Multi-Source App
```bash
streamlit run app_multi.py
```

## Commands Summary

| Task | Command |
|------|---------|
| Process Spring Docs | Already done (existing pipeline) |
| Process Org PDFs | `python embeddings/embed_org.py` |
| Store Org Embeddings | `python vector_store/chroma_store_org.py` |
| Run Original App | `streamlit run app.py` |
| Run Multi-Source App | `streamlit run app_multi.py` |

## How It Works

### Separate Collections in ChromaDB
- `spring_boot_docs` - Contains Spring Boot documentation
- `organization_docs` - Contains your organization's PDF content

### Query Options
In the multi-source app, you can choose:
- 🍃 **Spring Boot Docs** - Search only Spring documentation
- 🏢 **Organization Docs** - Search only your PDFs
- 🔄 **Both Sources** - Search everything

## Supported PDF Types
- Brochures
- Course catalogs
- Product information
- Any text-based PDF documents

## Notes
- PDFs with scanned images (no text layer) won't work well
- Large PDFs are automatically chunked with overlap for better context
- Each source is stored separately for clean organization
