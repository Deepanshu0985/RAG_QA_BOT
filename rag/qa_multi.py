"""
Multi-source QA Module
Supports querying Spring Boot docs, Organization docs, or both
Optimized for accurate retrieval and answer generation
"""
import requests
import chromadb
import re
from typing import List, Dict, Literal

CHROMA_DIR = "data/chroma_db"

OLLAMA_EMBED_URL = "http://localhost:11434/api/embeddings"
OLLAMA_GEN_URL = "http://localhost:11434/api/generate"

EMBED_MODEL = "nomic-embed-text"
LLM_MODEL = "phi3:mini"

# Optimized retrieval parameters
TOP_K = 8  # Retrieve more candidates
SIMILARITY_THRESHOLD = 0.35  # Filter threshold for relevance

# Technical abbreviations for query expansion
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
    "ssl": "SSL/TLS (Secure Sockets Layer)",
    "jwt": "JWT (JSON Web Token)",
    "oauth": "OAuth (Open Authorization)",
}

# Collection names
SPRING_COLLECTION = "spring_boot_docs"
ORG_COLLECTION = "organization_docs"

# Source types
SourceType = Literal["spring", "organization", "both"]


def enhance_query(question: str, source: str = "both") -> str:
    """Expand abbreviations and add context for better retrieval"""
    enhanced = question
    
    # Expand known abbreviations
    for abbr, expansion in ABBREVIATIONS.items():
        pattern = r'\b' + abbr + r'\b'
        if re.search(pattern, enhanced, re.IGNORECASE):
            enhanced = re.sub(pattern, expansion, enhanced, flags=re.IGNORECASE)
    
    # Add context hint based on source
    if source == "spring" and 'spring' not in enhanced.lower():
        enhanced = f"Spring Boot: {enhanced}"
    
    return enhanced


class MultiSourceQA:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=CHROMA_DIR)
        self._spring_collection = None
        self._org_collection = None
        self._spring_checked = False
        self._org_checked = False
    
    @property
    def spring_collection(self):
        """Get Spring Boot docs collection (with retry on failure)"""
        if self._spring_collection is None and not self._spring_checked:
            try:
                self._spring_collection = self.client.get_collection(SPRING_COLLECTION)
                self._spring_checked = True
            except Exception as e:
                print(f"Spring collection not found: {e}")
                self._spring_collection = None
        return self._spring_collection
    
    @property
    def org_collection(self):
        """Get Organization docs collection (with retry on failure)"""
        if self._org_collection is None and not self._org_checked:
            try:
                self._org_collection = self.client.get_collection(ORG_COLLECTION)
                self._org_checked = True
            except Exception as e:
                print(f"Organization collection not found: {e}")
                self._org_collection = None
        return self._org_collection
    
    def refresh_collections(self):
        """Force refresh of collection references"""
        self._spring_collection = None
        self._org_collection = None
        self._spring_checked = False
        self._org_checked = False
        # Trigger reload
        _ = self.spring_collection
        _ = self.org_collection
    
    def get_available_sources(self) -> List[str]:
        """Get list of available data sources"""
        sources = []
        if self.spring_collection is not None:
            sources.append("spring")
        if self.org_collection is not None:
            sources.append("organization")
        return sources
    
    def embed_question(self, question: str) -> List[float]:
        """Get embedding for question"""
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
    
    def retrieve_chunks(
        self, 
        question: str, 
        source: SourceType = "both",
        top_k: int = TOP_K
    ) -> List[Dict]:
        """Retrieve relevant chunks from specified source(s) with filtering"""
        # Enhance query for better matching
        enhanced_question = enhance_query(question, source)
        q_vector = self.embed_question(enhanced_question)
        chunks = []
        
        # Determine which collections to search
        if source == "spring" and self.spring_collection:
            results = self.spring_collection.query(
                query_embeddings=[q_vector],
                n_results=top_k,
                include=["documents", "metadatas", "distances"]
            )
            for i, doc in enumerate(results["documents"][0]):
                distance = results["distances"][0][i] if "distances" in results else 0
                # Filter by threshold but keep minimum results
                if distance <= SIMILARITY_THRESHOLD or len(chunks) < 3:
                    chunks.append({
                        "text": doc,
                        "source": results["metadatas"][0][i].get("source", "spring-boot"),
                        "category": "Spring Boot Docs",
                        "relevance": 1 - (distance / 2)
                    })
        
        elif source == "organization" and self.org_collection:
            results = self.org_collection.query(
                query_embeddings=[q_vector],
                n_results=top_k,
                include=["documents", "metadatas", "distances"]
            )
            for i, doc in enumerate(results["documents"][0]):
                distance = results["distances"][0][i] if "distances" in results else 0
                if distance <= SIMILARITY_THRESHOLD or len(chunks) < 3:
                    chunks.append({
                        "text": doc,
                        "source": results["metadatas"][0][i].get("source", "organization"),
                        "category": "Organization Docs",
                        "relevance": 1 - (distance / 2)
                    })
        
        elif source == "both":
            # Search both collections and merge results
            k_per_source = max(3, top_k // 2)
            
            if self.spring_collection:
                results = self.spring_collection.query(
                    query_embeddings=[q_vector],
                    n_results=k_per_source,
                    include=["documents", "metadatas", "distances"]
                )
                for i, doc in enumerate(results["documents"][0]):
                    distance = results["distances"][0][i] if "distances" in results else 0
                    if distance <= SIMILARITY_THRESHOLD or i < 2:
                        chunks.append({
                            "text": doc,
                            "source": results["metadatas"][0][i].get("source", "spring-boot"),
                            "category": "Spring Boot Docs",
                            "relevance": 1 - (distance / 2)
                        })
            
            if self.org_collection:
                results = self.org_collection.query(
                    query_embeddings=[q_vector],
                    n_results=k_per_source,
                    include=["documents", "metadatas", "distances"]
                )
                for i, doc in enumerate(results["documents"][0]):
                    distance = results["distances"][0][i] if "distances" in results else 0
                    if distance <= SIMILARITY_THRESHOLD or i < 2:
                        chunks.append({
                            "text": doc,
                            "source": results["metadatas"][0][i].get("source", "organization"),
                            "category": "Organization Docs",
                            "relevance": 1 - (distance / 2)
                        })
        
        # Sort all chunks by relevance
        chunks.sort(key=lambda x: x.get("relevance", 0), reverse=True)
        
        # Return top results
        return chunks[:6]
    
    def build_prompt(self, context_chunks: List[Dict], question: str, source: SourceType) -> str:
        """Build optimized prompt based on source type"""
        # Format context with relevance and source indicators
        context_parts = []
        for i, chunk in enumerate(context_chunks, 1):
            relevance = chunk.get('relevance', 0)
            relevance_indicator = "★★★" if relevance > 0.8 else "★★" if relevance > 0.6 else "★"
            category = chunk.get('category', 'Document')
            context_parts.append(f"[Source {i}: {category}] {relevance_indicator}\n{chunk['text']}")
        
        context_text = "\n\n---\n\n".join(context_parts)
        
        if source == "spring":
            assistant_role = "Spring Boot expert"
            domain = "Spring Boot documentation"
        elif source == "organization":
            assistant_role = "Organization knowledge expert"
            domain = "organization documentation"
        else:
            assistant_role = "technical expert with access to Spring Boot and organization documentation"
            domain = "the provided documentation"
        
        prompt = f"""You are a {assistant_role}. Your task is to provide accurate, helpful answers.

INSTRUCTIONS:
1. Answer the question using ONLY information from {domain} provided below
2. Be specific - include relevant details, code examples, or configuration when available
3. If the context has partial information, provide what you can and note any gaps
4. If the answer is NOT in the context, say: "Based on the provided documentation, I couldn't find specific information about this."
5. Keep your answer clear, concise, and well-structured

DOCUMENTATION CONTEXT:
{context_text}

QUESTION: {question}

ANSWER:"""
        return prompt
    
    def generate_answer(self, prompt: str) -> str:
        """Generate answer using LLM"""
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
    
    def ask(
        self, 
        question: str, 
        source: SourceType = "both"
    ) -> str:
        """Ask a question and get an answer from specified source(s)"""
        chunks = self.retrieve_chunks(question, source)
        
        if not chunks:
            return "No relevant documents found. Please make sure the vector store is populated."
        
        prompt = self.build_prompt(chunks, question, source)
        return self.generate_answer(prompt)


# Create singleton instance
_qa_instance = None

def get_qa_instance() -> MultiSourceQA:
    global _qa_instance
    if _qa_instance is None:
        _qa_instance = MultiSourceQA()
    return _qa_instance


# Convenience functions for backward compatibility
def ask(question: str, source: SourceType = "both") -> str:
    return get_qa_instance().ask(question, source)

def retrieve_chunks(question: str, source: SourceType = "both") -> List[Dict]:
    return get_qa_instance().retrieve_chunks(question, source)

def get_available_sources() -> List[str]:
    return get_qa_instance().get_available_sources()


if __name__ == "__main__":
    qa = get_qa_instance()
    
    print("Available sources:", qa.get_available_sources())
    
    question = "What is Spring Boot?"
    print(f"\nQuestion: {question}")
    print(f"Source: spring\n")
    
    answer = qa.ask(question, source="spring")
    print(f"Answer: {answer}")
