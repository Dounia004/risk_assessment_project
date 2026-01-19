"""
Document Loader Module
Loads and parses project artifacts from the data/ directory.
Supports: PDF, DOCX, TXT, MD, CSV
"""

import os
from pathlib import Path
from typing import List, Dict
from pypdf import PdfReader
import chardet


class DocumentLoader:
    """Loads documents from the data/ directory"""
    
    def __init__(self, data_dir: str = "data"):
        """
        Initialize the DocumentLoader
        
        Args:
            data_dir: Path to the data directory (default: 'data')
        """
        self.data_dir = Path(data_dir)
        if not self.data_dir.exists():
            self.data_dir.mkdir(parents=True, exist_ok=True)
            print(f"✅ Created data directory: {self.data_dir}")
    
    def load_all_documents(self) -> List[Dict[str, str]]:
        """
        Load all supported documents from the data directory
        
        Returns:
            List of dictionaries containing 'filename', 'content', and 'file_type'
        """
        documents = []
        
        if not any(self.data_dir.iterdir()):
            print(f"⚠️ No files found in {self.data_dir}")
            return documents
        
        for file_path in self.data_dir.rglob("*"):
            if file_path.is_file():
                try:
                    content = self._load_file(file_path)
                    if content:
                        documents.append({
                            "filename": file_path.name,
                            "filepath": str(file_path),
                            "content": content,
                            "file_type": file_path.suffix.lower()
                        })
                        print(f"✅ Loaded: {file_path.name}")
                except Exception as e:
                    print(f"❌ Error loading {file_path.name}: {str(e)}")
        
        print(f"\n📂 Total documents loaded: {len(documents)}")
        return documents
    
    def _load_file(self, file_path: Path) -> str:
        """
        Load a single file based on its extension
        
        Args:
            file_path: Path to the file
            
        Returns:
            File content as string
        """
        extension = file_path.suffix.lower()
        
        if extension == ".pdf":
            return self._load_pdf(file_path)
        elif extension in [".txt", ".md"]:
            return self._load_text(file_path)
        elif extension == ".csv":
            return self._load_csv(file_path)
        elif extension == ".docx":
            return self._load_docx(file_path)
        else:
            print(f"⚠️ Unsupported file type: {extension}")
            return ""
    
    def _load_pdf(self, file_path: Path) -> str:
        """Load PDF file"""
        try:
            reader = PdfReader(str(file_path))
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            raise Exception(f"PDF parsing error: {str(e)}")
    
    def _load_text(self, file_path: Path) -> str:
        """Load text or markdown file"""
        try:
            # Detect encoding
            with open(file_path, 'rb') as f:
                raw_data = f.read()
                result = chardet.detect(raw_data)
                encoding = result['encoding'] or 'utf-8'
            
            # Read with detected encoding
            with open(file_path, 'r', encoding=encoding) as f:
                return f.read().strip()
        except Exception as e:
            raise Exception(f"Text file reading error: {str(e)}")
    
    def _load_csv(self, file_path: Path) -> str:
        """Load CSV file and convert to text"""
        try:
            import pandas as pd
            df = pd.read_csv(file_path)
            # Convert to readable text format
            return f"CSV Data from {file_path.name}:\n\n{df.to_string()}"
        except Exception as e:
            raise Exception(f"CSV parsing error: {str(e)}")
    
    def _load_docx(self, file_path: Path) -> str:
        """Load DOCX file"""
        try:
            import docx
            doc = docx.Document(str(file_path))
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text.strip()
        except ImportError:
            print("⚠️ python-docx not installed. Install with: pip install python-docx")
            return ""
        except Exception as e:
            raise Exception(f"DOCX parsing error: {str(e)}")


if __name__ == "__main__":
    # Test the loader
    print("🧪 Testing DocumentLoader...\n")
    loader = DocumentLoader()
    docs = loader.load_all_documents()
    
    if docs:
        print(f"\n📄 Sample from first document:")
        print(f"Filename: {docs[0]['filename']}")
        print(f"Content preview: {docs[0]['content'][:200]}...")
    else:
        print("\n⚠️ No documents found. Add files to the 'data/' directory.")
