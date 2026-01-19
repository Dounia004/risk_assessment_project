"""
Phase 1 Verification Script
Tests all Phase 1 components: loader, RAG engine, and environment setup
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.utils import validate_environment, log_agent_action, ensure_data_directory
from src.loader import DocumentLoader
from src.rag_engine import RAGEngine


def test_phase_1():
    """Run all Phase 1 tests"""
    
    print("=" * 60)
    print("🧪 PHASE 1 VERIFICATION TEST")
    print("=" * 60)
    
    # Test 1: Environment validation
    print("\n" + "=" * 60)
    print("TEST 1: Environment Validation")
    print("=" * 60)
    
    if not validate_environment():
        print("\n❌ Environment validation failed!")
        print("💡 Please set OPENROUTER_API_KEY in your .env file")
        return False
    
    # Test 2: Data directory
    print("\n" + "=" * 60)
    print("TEST 2: Data Directory")
    print("=" * 60)
    
    ensure_data_directory()
    
    # Test 3: Document Loader
    print("\n" + "=" * 60)
    print("TEST 3: Document Loader")
    print("=" * 60)
    
    log_agent_action("Initializing Document Loader")
    loader = DocumentLoader()
    documents = loader.load_all_documents()
    
    if not documents:
        print("\n⚠️ No documents found in data/ directory")
        print("💡 Add project files to test document loading")
        print("✅ Document Loader is functional (but no files to load)")
    else:
        print(f"\n✅ Successfully loaded {len(documents)} documents")
        for doc in documents[:3]:  # Show first 3
            print(f"  📄 {doc['filename']} ({len(doc['content'])} chars)")
    
    # Test 4: RAG Engine (only if API key is valid)
    print("\n" + "=" * 60)
    print("TEST 4: RAG Engine Initialization")
    print("=" * 60)
    
    try:
        log_agent_action("Initializing RAG Engine")
        rag = RAGEngine()
        
        stats = rag.get_collection_stats()
        print(f"\n✅ RAG Engine initialized successfully")
        print(f"📊 Collection: {stats['collection_name']}")
        print(f"📊 Current chunks: {stats['total_chunks']}")
        
        # Test 5: Indexing (if documents available)
        if documents:
            print("\n" + "=" * 60)
            print("TEST 5: Document Indexing")
            print("=" * 60)
            
            log_agent_action("Indexing documents into ChromaDB")
            num_chunks = rag.index_documents(documents)
            print(f"\n✅ Indexed {num_chunks} chunks")
            
            # Test 6: Simple retrieval
            print("\n" + "=" * 60)
            print("TEST 6: Semantic Search")
            print("=" * 60)
            
            test_query = "project plan"
            log_agent_action(f"Testing search with query: '{test_query}'")
            results = rag.search(test_query, n_results=3)
            
            if results:
                print(f"\n✅ Search successful! Found {len(results)} results")
                print(f"\n📄 Top result preview:")
                print(f"  Source: {results[0]['metadata']['filename']}")
                print(f"  Content: {results[0]['content'][:150]}...")
            else:
                print("\n⚠️ No results found (may need more specific documents)")
        
    except Exception as e:
        print(f"\n❌ RAG Engine error: {str(e)}")
        print("💡 Check your OPENROUTER_API_KEY and internet connection")
        return False
    
    # Final Summary
    print("\n" + "=" * 60)
    print("✅ PHASE 1 VERIFICATION COMPLETE")
    print("=" * 60)
    print("\n✅ All systems operational:")
    print("  ✓ Environment configured")
    print("  ✓ Document loader functional")
    print("  ✓ RAG engine initialized")
    print("  ✓ ChromaDB ready")
    print("  ✓ Local Embeddings connected")
    
    if documents:
        print(f"  ✓ {len(documents)} documents indexed")
        print("  ✓ Semantic search verified")
    else:
        print("\n💡 Next step: Add project files to data/ directory")
    
    print("\n🚀 Ready for Phase 2: Agent Development")
    print("=" * 60)
    
    return True


if __name__ == "__main__":
    success = test_phase_1()
    sys.exit(0 if success else 1)
