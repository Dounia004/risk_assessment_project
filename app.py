"""
Flask Backend for Risk Analysis Dashboard
Phase 3: Frontend & Visualization
"""

import os
import sys
from flask import Flask, jsonify, send_from_directory, request
from flask_cors import CORS
from werkzeug.utils import secure_filename

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.loader import DocumentLoader
from src.rag_engine import RAGEngine
from src.agent import RiskAnalysisAgent

# Config
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'data')
ALLOWED_EXTENSIONS = {'txt', 'md', 'pdf', 'csv', 'docx'}

# Initialize Flask app
app = Flask(__name__, static_folder='frontend', static_url_path='')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
CORS(app)

# Global cache for RAG engine and agent (initialized on first request)
_rag_engine = None
_agent = None


def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_agent(force_rebuild=False):
    """
    Lazy initialization of RAG engine and agent.
    This prevents re-indexing on every request.
    """
    global _rag_engine, _agent
    
    # If force_rebuild is True, we want to clear everything and start fresh
    if force_rebuild:
        print("🔄 Forcing rebuild of RAG Engine and Agent...")
        if _rag_engine:
            try:
                print("🧹 Clearing existing ChromaDB collection...")
                _rag_engine.clear_collection()
            except Exception as e:
                print(f"⚠️ Warning during collection clear: {e}")
        
        _rag_engine = None
        _agent = None

        # Delete old Chroma DB folder physically if possible
        import shutil
        chroma_db_path = os.path.join(os.path.dirname(__file__), 'chroma_db')
        if os.path.exists(chroma_db_path):
            try:
                shutil.rmtree(chroma_db_path)
                print(f"🗑️ Deleted old Chroma DB folder: {chroma_db_path}")
            except Exception as e:
                print(f"⚠️ Could not delete Chroma DB folder (might be locked): {e}")

    if _agent is None:
        print("🔧 Initializing RAG Engine and Agent...")
        
        # Load documents
        loader = DocumentLoader()
        documents = loader.load_all_documents()
        
        # Initialize RAG
        _rag_engine = RAGEngine()
        
        # Check if already indexed or if we need to re-index (force_rebuild=True cleared it)
        stats = _rag_engine.get_collection_stats()
        if stats['total_chunks'] == 0:
            print("📚 Indexing documents...")
            _rag_engine.index_documents(documents)
        else:
            print(f"✅ Using existing index ({stats['total_chunks']} chunks)")
        
        # Initialize agent
        _agent = RiskAnalysisAgent(_rag_engine, max_iterations=3)
        print("✅ Agent ready!")
    
    return _agent


@app.route('/upload', methods=['POST'])
def upload_files():
    """
    Upload and re-index documents
    """
    if 'files' not in request.files:
        return jsonify({'success': False, 'error': 'No file part'}), 400
    
    files = request.files.getlist('files')
    saved_files = []
    
    print("\n" + "="*60)
    print(f"📂 Processing upload of {len(files)} files...")
    print("="*60)

    try:
        if not files or files[0].filename == '':
            return jsonify({'success': False, 'error': 'No selected file'}), 400

        # Ensure upload dir exists
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        
        # Iterate and save each file individually
        for file in files:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(save_path)
                saved_files.append(filename)
                print(f"  ✓ Saved: {filename}")
        
        if not saved_files:
            return jsonify({'success': False, 'error': 'No valid files saved'}), 400



        # Force re-index and re-initialize Agent
        print("🔄 Triggering re-index and agent re-initialization...")
        get_agent(force_rebuild=True)
        
        return jsonify({
            'success': True,
            'message': f'Successfully uploaded and indexed {len(saved_files)} files',
            'files': saved_files
        })

    except Exception as e:
        print(f"❌ Upload failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/')
def index():
    """Serve the main HTML page"""
    return send_from_directory('frontend', 'index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    """
    Main endpoint: Trigger risk analysis
    Returns JSON list of risks
    """
    try:
        print("\n" + "="*60)
        print("🚀 Starting risk analysis...")
        print("="*60)
        
        # Get cached agent
        agent = get_agent()
        
        # Run analysis
        risks = agent.analyze_project()
        
        print(f"\n✅ Analysis complete: {len(risks)} risks identified")
        
        # Return JSON response
        return jsonify({
            'success': True,
            'risk_count': len(risks),
            'risks': risks
        })
        
    except Exception as e:
        print(f"❌ Error during analysis: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'agent_initialized': _agent is not None
    })


if __name__ == '__main__':
    print("\n" + "="*60)
    print("🌐 RISK ANALYSIS DASHBOARD - PHASE 3")
    print("="*60)
    print("\n🚀 Starting Flask server...")
    print("📍 Open your browser to: http://localhost:5000")
    print("\n💡 Press Ctrl+C to stop\n")
    
    # IMPORTANT FIX: disable Flask reloader + debug
    port = int(os.environ.get("PORT", 5000))  # Required for Railway

    app.run(
        debug=False,
        use_reloader=False,
        host='0.0.0.0',
        port=port
    )
