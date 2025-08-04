#!/usr/bin/env python3
"""
Document Processor for D2C Platform
Handles PDF, CSV, and other file formats for vector database ingestion
"""

import os
import csv
import json
import re
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import sqlite3

# Try to import optional dependencies
try:
    import PyPDF2
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
    print("⚠️ PyPDF2 not installed. PDF processing disabled. Install with: pip install PyPDF2")

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False
    print("⚠️ Pandas not installed. CSV processing limited. Install with: pip install pandas")

class DocumentProcessor:
    def __init__(self, vector_store):
        """Initialize document processor with vector store"""
        self.vector_store = vector_store
        print("📄 Document Processor initialized")
    
    def process_pdf(self, file_path: str, category: str = "document") -> List[Dict[str, Any]]:
        """Process PDF file and extract text chunks"""
        if not PDF_AVAILABLE:
            print("❌ PDF processing not available. Install PyPDF2: pip install PyPDF2")
            return []
        
        try:
            print(f"📄 Processing PDF: {file_path}")
            
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                chunks = []
                
                for page_num, page in enumerate(pdf_reader.pages):
                    text = page.extract_text()
                    if text.strip():
                        # Split text into manageable chunks (max 1000 characters)
                        text_chunks = self._split_text(text, max_length=1000)
                        
                        for chunk_num, chunk in enumerate(text_chunks):
                            chunk_id = f"pdf_{os.path.basename(file_path)}_{page_num}_{chunk_num}"
                            chunks.append({
                                "id": chunk_id,
                                "title": f"Page {page_num + 1} - Chunk {chunk_num + 1}",
                                "content": chunk,
                                "category": category,
                                "source": file_path,
                                "page": page_num + 1,
                                "chunk": chunk_num + 1
                            })
                
                print(f"✅ Extracted {len(chunks)} chunks from PDF")
                return chunks
                
        except Exception as e:
            print(f"❌ Error processing PDF {file_path}: {e}")
            return []
    
    def process_csv(self, file_path: str, category: str = "data") -> List[Dict[str, Any]]:
        """Process CSV file and extract structured data"""
        try:
            print(f"📊 Processing CSV: {file_path}")
            
            if PANDAS_AVAILABLE:
                # Use pandas for better CSV handling
                df = pd.read_csv(file_path)
                chunks = []
                
                # Process each row as a potential knowledge item
                for index, row in df.iterrows():
                    # Convert row to text representation
                    row_text = " ".join([f"{col}: {val}" for col, val in row.items() if pd.notna(val)])
                    
                    if row_text.strip():
                        chunk_id = f"csv_{os.path.basename(file_path)}_{index}"
                        chunks.append({
                            "id": chunk_id,
                            "title": f"Row {index + 1}",
                            "content": row_text,
                            "category": category,
                            "source": file_path,
                            "row": index + 1,
                            "data": row.to_dict()
                        })
                
                print(f"✅ Extracted {len(chunks)} rows from CSV")
                return chunks
            else:
                # Fallback to basic CSV processing
                chunks = []
                with open(file_path, 'r', encoding='utf-8') as file:
                    csv_reader = csv.DictReader(file)
                    for index, row in enumerate(csv_reader):
                        row_text = " ".join([f"{col}: {val}" for col, val in row.items() if val])
                        
                        if row_text.strip():
                            chunk_id = f"csv_{os.path.basename(file_path)}_{index}"
                            chunks.append({
                                "id": chunk_id,
                                "title": f"Row {index + 1}",
                                "content": row_text,
                                "category": category,
                                "source": file_path,
                                "row": index + 1,
                                "data": row
                            })
                
                print(f"✅ Extracted {len(chunks)} rows from CSV")
                return chunks
                
        except Exception as e:
            print(f"❌ Error processing CSV {file_path}: {e}")
            return []
    
    def process_txt(self, file_path: str, category: str = "document") -> List[Dict[str, Any]]:
        """Process text file and extract chunks"""
        try:
            print(f"📝 Processing TXT: {file_path}")
            
            with open(file_path, 'r', encoding='utf-8') as file:
                text = file.read()
                
            # Split text into manageable chunks
            text_chunks = self._split_text(text, max_length=1000)
            chunks = []
            
            for chunk_num, chunk in enumerate(text_chunks):
                chunk_id = f"txt_{os.path.basename(file_path)}_{chunk_num}"
                chunks.append({
                    "id": chunk_id,
                    "title": f"Chunk {chunk_num + 1}",
                    "content": chunk,
                    "category": category,
                    "source": file_path,
                    "chunk": chunk_num + 1
                })
            
            print(f"✅ Extracted {len(chunks)} chunks from TXT")
            return chunks
            
        except Exception as e:
            print(f"❌ Error processing TXT {file_path}: {e}")
            return []
    
    def process_json(self, file_path: str, category: str = "data") -> List[Dict[str, Any]]:
        """Process JSON file and extract structured data"""
        try:
            print(f"📋 Processing JSON: {file_path}")
            
            with open(file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
            
            chunks = []
            
            if isinstance(data, list):
                # Handle array of objects
                for index, item in enumerate(data):
                    if isinstance(item, dict):
                        item_text = " ".join([f"{key}: {value}" for key, value in item.items()])
                        chunk_id = f"json_{os.path.basename(file_path)}_{index}"
                        chunks.append({
                            "id": chunk_id,
                            "title": f"Item {index + 1}",
                            "content": item_text,
                            "category": category,
                            "source": file_path,
                            "index": index + 1,
                            "data": item
                        })
            elif isinstance(data, dict):
                # Handle single object
                item_text = " ".join([f"{key}: {value}" for key, value in data.items()])
                chunk_id = f"json_{os.path.basename(file_path)}_0"
                chunks.append({
                    "id": chunk_id,
                    "title": "Data",
                    "content": item_text,
                    "category": category,
                    "source": file_path,
                    "data": data
                })
            
            print(f"✅ Extracted {len(chunks)} items from JSON")
            return chunks
            
        except Exception as e:
            print(f"❌ Error processing JSON {file_path}: {e}")
            return []
    
    def _split_text(self, text: str, max_length: int = 1000) -> List[str]:
        """Split text into chunks of specified length"""
        # Split by sentences first
        sentences = re.split(r'[.!?]+', text)
        chunks = []
        current_chunk = ""
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            # If adding this sentence would exceed max_length, save current chunk
            if len(current_chunk) + len(sentence) > max_length and current_chunk:
                chunks.append(current_chunk.strip())
                current_chunk = sentence
            else:
                current_chunk += " " + sentence
        
        # Add the last chunk
        if current_chunk.strip():
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def ingest_document(self, file_path: str, category: str = "document") -> bool:
        """Ingest a document into the vector store"""
        try:
            if not os.path.exists(file_path):
                print(f"❌ File not found: {file_path}")
                return False
            
            file_extension = os.path.splitext(file_path)[1].lower()
            chunks = []
            
            # Process based on file type
            if file_extension == '.pdf':
                chunks = self.process_pdf(file_path, category)
            elif file_extension == '.csv':
                chunks = self.process_csv(file_path, category)
            elif file_extension == '.txt':
                chunks = self.process_txt(file_path, category)
            elif file_extension == '.json':
                chunks = self.process_json(file_path, category)
            else:
                print(f"❌ Unsupported file type: {file_extension}")
                return False
            
            # Add chunks to vector store
            for chunk in chunks:
                self.vector_store.add_knowledge_base(
                    title=chunk["title"],
                    content=chunk["content"],
                    category=chunk["category"],
                    metadata={
                        "source": chunk["source"],
                        "chunk_id": chunk["id"],
                        "file_type": file_extension[1:],
                        **{k: v for k, v in chunk.items() if k not in ["title", "content", "category"]}
                    }
                )
            
            print(f"✅ Successfully ingested {len(chunks)} chunks from {file_path}")
            return True
            
        except Exception as e:
            print(f"❌ Error ingesting document {file_path}: {e}")
            return False
    
    def ingest_directory(self, directory_path: str, category: str = "document") -> Dict[str, Any]:
        """Ingest all supported documents from a directory"""
        try:
            if not os.path.exists(directory_path):
                print(f"❌ Directory not found: {directory_path}")
                return {"success": False, "error": "Directory not found"}
            
            supported_extensions = ['.pdf', '.csv', '.txt', '.json']
            results = {
                "success": True,
                "total_files": 0,
                "processed_files": 0,
                "failed_files": [],
                "total_chunks": 0
            }
            
            for filename in os.listdir(directory_path):
                file_path = os.path.join(directory_path, filename)
                if os.path.isfile(file_path):
                    file_extension = os.path.splitext(filename)[1].lower()
                    
                    if file_extension in supported_extensions:
                        results["total_files"] += 1
                        
                        if self.ingest_document(file_path, category):
                            results["processed_files"] += 1
                            # Count chunks (approximate)
                            if file_extension == '.pdf':
                                results["total_chunks"] += 10  # Approximate
                            elif file_extension == '.csv':
                                results["total_chunks"] += 5   # Approximate
                            else:
                                results["total_chunks"] += 3   # Approximate
                        else:
                            results["failed_files"].append(filename)
            
            print(f"✅ Directory ingestion complete: {results['processed_files']}/{results['total_files']} files processed")
            return results
            
        except Exception as e:
            print(f"❌ Error ingesting directory {directory_path}: {e}")
            return {"success": False, "error": str(e)}
    
    def search_documents(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Search through ingested documents"""
        return self.vector_store.search_knowledge_base(query, n_results)
    
    def get_document_stats(self) -> Dict[str, Any]:
        """Get statistics about ingested documents"""
        stats = self.vector_store.get_collection_stats()
        
        # Add document-specific stats
        cursor = self.vector_store.conn.cursor()
        cursor.execute('''
            SELECT category, COUNT(*) as count 
            FROM knowledge_base 
            WHERE title LIKE '%Page%' OR title LIKE '%Row%' OR title LIKE '%Chunk%'
            GROUP BY category
        ''')
        
        document_stats = cursor.fetchall()
        stats["documents"] = {
            "by_category": {row[0]: row[1] for row in document_stats},
            "total_documents": sum(row[1] for row in document_stats)
        }
        
        return stats 