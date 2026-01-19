"""
RAG Engine Module
Handles embedding generation, vector storage (ChromaDB), and semantic search.
Uses Google AI embeddings (models/embedding-001).
"""

import os
from typing import List, Dict, Optional
from dotenv import load_dotenv
import chromadb
from chromadb.config import Settings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer

# Load environment variables
load_dotenv()


class RAGEngine:
    """RAG Engine for document embedding and retrieval"""
    
    def __init__(self, persist_directory: str = "./chroma_db"):
        """
        Initialize the RAG Engine
        
        Args:
            persist_directory: Directory to persist ChromaDB
        """
        self.persist_directory = persist_directory
        
        
        print("🔧 Initializing Local Embeddings (all-MiniLM-L6-v2)...")
        self.embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

        
        # Initialize ChromaDB
        print("🔧 Initializing ChromaDB...")
        self.client = chromadb.PersistentClient(path=persist_directory)
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="project_documents",
            metadata={"hnsw:space": "cosine"}
        )
        
        # Text splitter for chunking
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
        
        print("✅ RAG Engine initialized successfully")
    
    def index_documents(self, documents: List[Dict[str, str]]) -> int:
        """
        Index documents into ChromaDB
        
        Args:
            documents: List of document dictionaries with 'filename', 'content', 'filepath'
            
        Returns:
            Number of chunks indexed
        """
        if not documents:
            print("⚠️ No documents to index")
            return 0
        
        print(f"\n📚 Indexing {len(documents)} documents...")
        
        all_chunks = []
        all_metadatas = []
        all_ids = []
        
        chunk_id = 0
        
        for doc in documents:
            # Split document into chunks
            chunks = self.text_splitter.split_text(doc['content'])
            
            for i, chunk in enumerate(chunks):
                all_chunks.append(chunk)
                all_metadatas.append({
                    "filename": doc['filename'],
                    "filepath": doc['filepath'],
                    "chunk_index": i,
                    "total_chunks": len(chunks)
                })
                all_ids.append(f"doc_{chunk_id}")
                chunk_id += 1
        
        # Generate embeddings and store in batches
        batch_size = 100
        total_chunks = len(all_chunks)
        
        for i in range(0, total_chunks, batch_size):
            batch_chunks = all_chunks[i:i+batch_size]
            batch_metadatas = all_metadatas[i:i+batch_size]
            batch_ids = all_ids[i:i+batch_size]
            
            print(f"  📊 Processing batch {i//batch_size + 1}/{(total_chunks + batch_size - 1)//batch_size}...")
            
            # Generate embeddings
            embeddings = self.embedding_model.encode(batch_chunks)

            
            # Add to ChromaDB
            self.collection.add(
                embeddings=embeddings,
                documents=batch_chunks,
                metadatas=batch_metadatas,
                ids=batch_ids
            )
        
        print(f"Indexed {total_chunks} chunks from {len(documents)} documents")
        return total_chunks
    
    def search(self, query: str, n_results: int = 5) -> List[Dict]:
        """
        Search for relevant documents using semantic similarity
        
        Args:
            query: Search query
            n_results: Number of results to return
            
        Returns:
            List of relevant document chunks with metadata
        """
        print(f"\n🔍 Searching for: '{query}'")
        
        # Generate query embedding
        query_embedding = self.embedding_model.encode([query])[0]

        
        # Search in ChromaDB
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
        
        # Format results
        formatted_results = []
        
        if results['documents'] and results['documents'][0]:
            for i in range(len(results['documents'][0])):
                formatted_results.append({
                    "content": results['documents'][0][i],
                    "metadata": results['metadatas'][0][i],
                    "distance": results['distances'][0][i] if 'distances' in results else None
                })
            
            print(f"✅ Found {len(formatted_results)} relevant chunks")
        else:
            print("⚠️ No results found")
        
        return formatted_results
    
    def get_collection_stats(self) -> Dict:
        """Get statistics about the indexed collection"""
        count = self.collection.count()
        return {
            "total_chunks": count,
            "collection_name": self.collection.name
        }
    
    def clear_collection(self):
        """Clear all documents from the collection"""
        self.client.delete_collection(name="project_documents")
        self.collection = self.client.get_or_create_collection(
            name="project_documents",
            metadata={"hnsw:space": "cosine"}
        )
        print("🗑️ Collection cleared")


if __name__ == "__main__":
    # Test the RAG engine
    print("🧪 Testing RAG Engine...\n")
    
    try:
        # Initialize
        rag = RAGEngine()
        
        # Test with sample documents
        test_docs = [
            {
                "filename": "test_plan.txt",
                "filepath": "data/test_plan.txt",
                "content": "Project Plan: The project aims to deliver a web application by Q3 2024. Key milestones include backend development in Q1, frontend in Q2, and testing in Q3."
            }
        ]
        
        # Index
        rag.index_documents(test_docs)
        
        # Search
        results = rag.search("timeline and milestones")
        
        if results:
            print(f"\n📄 Top result:")
            print(f"Content: {results[0]['content'][:200]}...")
            print(f"Source: {results[0]['metadata']['filename']}")
        
        # Stats
        stats = rag.get_collection_stats()
        print(f"\n📊 Collection stats: {stats}")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        print("\n💡 Make sure GOOGLE_API_KEY is set in your .env file")
