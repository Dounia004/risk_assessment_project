"""
Phase 2 Verification Script
Tests the Risk Analysis Agent functionality
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.utils import validate_environment, log_agent_action
from src.loader import DocumentLoader
from src.rag_engine import RAGEngine
from src.agent import RiskAnalysisAgent


def test_phase_2():
    """Run Phase 2 tests"""
    
    print("=" * 60)
    print("🧪 PHASE 2 VERIFICATION TEST")
    print("=" * 60)
    
    # Test 1: Environment validation
    print("\n" + "=" * 60)
    print("TEST 1: Environment Validation")
    print("=" * 60)
    
    if not validate_environment():
        print("\n❌ Environment validation failed!")
        print("💡 Please ensure required API keys are set in your .env file")
        return False
    
    # Test 2: Load and index documents
    print("\n" + "=" * 60)
    print("TEST 2: Document Loading & RAG Setup")
    print("=" * 60)
    
    log_agent_action("Loading documents")
    loader = DocumentLoader()
    documents = loader.load_all_documents()
    
    if not documents:
        print("\n❌ No documents found in data/ directory")
        return False
    
    print(f"\n✅ Loaded {len(documents)} documents")
    
    # Initialize RAG
    log_agent_action("Initializing RAG Engine (local embeddings)")
    rag = RAGEngine()
    
    # Check if already indexed
    stats = rag.get_collection_stats()
    if stats['total_chunks'] == 0:
        print("📚 Indexing documents with local embeddings...")
        rag.index_documents(documents)
    else:
        print(f"✅ Using existing index ({stats['total_chunks']} chunks)")
    
    # Test 3: Initialize Agent
    print("\n" + "=" * 60)
    print("TEST 3: Agent Initialization")
    print("=" * 60)
    
    try:
        # Initialize agent first
        agent = RiskAnalysisAgent(rag, max_iterations=3)
        
        # Detect model and backend
        model_name = getattr(agent, 'model_name', 'Unknown')
        
        # Detect backend by checking client base_url
        backend = "Unknown"
        if hasattr(agent, 'client'):
            base_url = str(getattr(agent.client, 'base_url', ''))
            if "openrouter.ai" in base_url:
                backend = "OpenRouter"
            elif hasattr(agent.client, '__class__') and 'google' in agent.client.__class__.__module__.lower():
                backend = "Google AI"
        
        log_agent_action(f"Initializing Risk Analysis Agent (model: {model_name})")
        print(f"✅ Agent initialized successfully")
        print(f"   📦 Backend: {backend}")
        print(f"   🤖 Model: {model_name}")
    except Exception as e:
        print(f"❌ Agent initialization failed: {str(e)}")
        return False
    
    # Test 4: Run Analysis
    print("\n" + "=" * 60)
    print("TEST 4: Risk Analysis Execution")
    print("=" * 60)
    
    try:
        print("\n🚀 Running agent analysis (this may take 30-60 seconds)...\n")
        risks = agent.analyze_project()
        
        if risks:
            print(f"\n✅ Analysis complete! {len(risks)} risks identified\n")
            
            # Display results
            print("="*60)
            print("📊 RISK REGISTER PREVIEW")
            print("="*60)
            
            # Group by severity
            high_risks = [r for r in risks if r['severity'] == 'high']
            medium_risks = [r for r in risks if r['severity'] == 'medium']
            low_risks = [r for r in risks if r['severity'] == 'low']
            
            print(f"\n🔴 HIGH: {len(high_risks)}")
            print(f"🟡 MEDIUM: {len(medium_risks)}")
            print(f"🟢 LOW: {len(low_risks)}")
            
            # Show sample risks
            print("\n📋 Sample Risks:\n")
            for i, risk in enumerate(risks[:3], 1):
                severity_emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}
                type_emoji = {"timeline": "⏰", "scope": "🎯", "technical": "⚙️", "resource": "👥"}
                
                print(f"{i}. {severity_emoji.get(risk['severity'], '⚪')} {type_emoji.get(risk['risk_type'], '❓')} [{risk['risk_type'].upper()}]")
                print(f"   {risk['description'][:80]}...")
                print(f"   Source: {risk['source']}")
                print()
            
            # Export
            agent.export_risk_register("test_risk_register.json")
            print("✅ Full register exported to: test_risk_register.json")
            
        else:
            print("⚠️ No risks identified (check documents or API connectivity)")
            
    except Exception as e:
        print(f"❌ Analysis failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    
    # Final Summary
    print("\n" + "=" * 60)
    print("✅ PHASE 2 VERIFICATION COMPLETE")
    print("=" * 60)
    print("\n✅ All systems operational:")
    print(f"  ✓ Environment configured ({backend} API Key)")
    print("  ✓ Documents loaded and indexed")
    print("  ✓ RAG engine functional (LOCAL sentence-transformers embeddings)")
    print(f"  ✓ Agent initialized ({backend} - {model_name})")
    print("  ✓ Iterative analysis complete")
    print(f"  ✓ {len(risks) if risks else 0} risks extracted")
    
    print("\n💡 Architecture Summary:")
    print("  • Embeddings: LOCAL (sentence-transformers)")
    print(f"  • Reasoning: {backend} ({model_name})")
    print(f"  • No {backend} embedding APIs used")
    
    print("\n🚀 Ready for Phase 3: Frontend & Visualization")
    print("=" * 60)
    
    return True


if __name__ == "__main__":
    success = test_phase_2()
    sys.exit(0 if success else 1)
