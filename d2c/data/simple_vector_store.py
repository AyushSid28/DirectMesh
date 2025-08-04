#!/usr/bin/env python3
"""
Simple Vector Database for D2C Platform
Uses basic text similarity without large model downloads
"""

import os
import json
import re
from typing import List, Dict, Any, Optional
from datetime import datetime
from difflib import SequenceMatcher
import sqlite3

class SimpleVectorStore:
    def __init__(self, db_path: str = "./simple_vector_db.sqlite"):
        """Initialize simple vector store with SQLite"""
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.create_tables()
        print(f"🔍 Simple Vector Store initialized at {db_path}")
    
    def create_tables(self):
        """Create database tables"""
        cursor = self.conn.cursor()
        
        # FAQs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS faqs (
                id TEXT PRIMARY KEY,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                category TEXT,
                created_at TEXT,
                keywords TEXT
            )
        ''')
        
        # Products table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT NOT NULL,
                price REAL,
                category TEXT,
                created_at TEXT,
                keywords TEXT
            )
        ''')
        
        # Conversations table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                customer_id TEXT,
                message TEXT NOT NULL,
                response TEXT NOT NULL,
                channel TEXT,
                created_at TEXT,
                keywords TEXT
            )
        ''')
        
        # Knowledge Base table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS knowledge_base (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                category TEXT,
                created_at TEXT,
                keywords TEXT
            )
        ''')
        
        self.conn.commit()
    
    def _extract_keywords(self, text: str) -> str:
        """Extract keywords from text for similarity matching"""
        # Simple keyword extraction
        text = text.lower()
        # Remove common words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them'}
        
        words = re.findall(r'\b\w+\b', text)
        keywords = [word for word in words if word not in stop_words and len(word) > 2]
        return ' '.join(keywords)
    
    def _calculate_similarity(self, query: str, text: str) -> float:
        """Calculate similarity between query and text"""
        query_keywords = self._extract_keywords(query)
        text_keywords = self._extract_keywords(text)
        
        # Use sequence matcher for similarity
        similarity = SequenceMatcher(None, query_keywords, text_keywords).ratio()
        
        # Also check for exact word matches
        query_words = set(query_keywords.split())
        text_words = set(text_keywords.split())
        word_overlap = len(query_words.intersection(text_words)) / max(len(query_words), 1)
        
        # Combine both similarity measures
        return (similarity + word_overlap) / 2
    
    def add_faq(self, question: str, answer: str, category: str = "general", metadata: Dict[str, Any] = None):
        """Add FAQ to vector store"""
        try:
            faq_id = f"faq_{datetime.now().timestamp()}"
            keywords = self._extract_keywords(question + " " + answer)
            
            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT INTO faqs (id, question, answer, category, created_at, keywords)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (faq_id, question, answer, category, datetime.now().isoformat(), keywords))
            
            self.conn.commit()
            print(f"✅ Added FAQ: {question[:50]}...")
            return faq_id
            
        except Exception as e:
            print(f"❌ Error adding FAQ: {e}")
            return None
    
    def add_product(self, name: str, description: str, price: float, category: str, metadata: Dict[str, Any] = None):
        """Add product to vector store"""
        try:
            product_id = f"product_{datetime.now().timestamp()}"
            keywords = self._extract_keywords(name + " " + description)
            
            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT INTO products (id, name, description, price, category, created_at, keywords)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (product_id, name, description, price, category, datetime.now().isoformat(), keywords))
            
            self.conn.commit()
            print(f"✅ Added Product: {name}")
            return product_id
            
        except Exception as e:
            print(f"❌ Error adding product: {e}")
            return None
    
    def add_conversation(self, customer_id: str, message: str, response: str, channel: str, metadata: Dict[str, Any] = None):
        """Add conversation to vector store"""
        try:
            conv_id = f"conv_{customer_id}_{datetime.now().timestamp()}"
            keywords = self._extract_keywords(message + " " + response)
            
            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT INTO conversations (id, customer_id, message, response, channel, created_at, keywords)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (conv_id, customer_id, message, response, channel, datetime.now().isoformat(), keywords))
            
            self.conn.commit()
            return conv_id
            
        except Exception as e:
            print(f"❌ Error adding conversation: {e}")
            return None
    
    def add_knowledge_base(self, title: str, content: str, category: str, metadata: Dict[str, Any] = None):
        """Add knowledge base article"""
        try:
            kb_id = f"kb_{datetime.now().timestamp()}"
            keywords = self._extract_keywords(title + " " + content)
            
            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT INTO knowledge_base (id, title, content, category, created_at, keywords)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (kb_id, title, content, category, datetime.now().isoformat(), keywords))
            
            self.conn.commit()
            print(f"✅ Added KB Article: {title}")
            return kb_id
            
        except Exception as e:
            print(f"❌ Error adding KB article: {e}")
            return None
    
    def search_faq(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Search FAQ by similarity"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('SELECT * FROM faqs')
            all_faqs = cursor.fetchall()
            
            # Calculate similarity for each FAQ
            results = []
            for faq in all_faqs:
                similarity = self._calculate_similarity(query, faq[1] + " " + faq[2])  # question + answer
                results.append({
                    "id": faq[0],
                    "question": faq[1],
                    "answer": faq[2],
                    "category": faq[3],
                    "similarity": similarity
                })
            
            # Sort by similarity and return top results
            results.sort(key=lambda x: x['similarity'], reverse=True)
            return results[:n_results]
            
        except Exception as e:
            print(f"❌ Error searching FAQ: {e}")
            return []
    
    def search_products(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Search products by similarity"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('SELECT * FROM products')
            all_products = cursor.fetchall()
            
            results = []
            for product in all_products:
                similarity = self._calculate_similarity(query, product[1] + " " + product[2])  # name + description
                results.append({
                    "id": product[0],
                    "name": product[1],
                    "description": product[2],
                    "price": product[3],
                    "category": product[4],
                    "similarity": similarity
                })
            
            results.sort(key=lambda x: x['similarity'], reverse=True)
            return results[:n_results]
            
        except Exception as e:
            print(f"❌ Error searching products: {e}")
            return []
    
    def search_knowledge_base(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Search knowledge base by similarity"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('SELECT * FROM knowledge_base')
            all_kb = cursor.fetchall()
            
            results = []
            for kb in all_kb:
                similarity = self._calculate_similarity(query, kb[1] + " " + kb[2])  # title + content
                results.append({
                    "id": kb[0],
                    "title": kb[1],
                    "content": kb[2],
                    "category": kb[3],
                    "similarity": similarity
                })
            
            results.sort(key=lambda x: x['similarity'], reverse=True)
            return results[:n_results]
            
        except Exception as e:
            print(f"❌ Error searching KB: {e}")
            return []
    
    def search_conversations(self, query: str, customer_id: Optional[str] = None, n_results: int = 5) -> List[Dict[str, Any]]:
        """Search conversations by similarity"""
        try:
            cursor = self.conn.cursor()
            if customer_id:
                cursor.execute('SELECT * FROM conversations WHERE customer_id = ?', (customer_id,))
            else:
                cursor.execute('SELECT * FROM conversations')
            
            all_conversations = cursor.fetchall()
            
            results = []
            for conv in all_conversations:
                similarity = self._calculate_similarity(query, conv[2] + " " + conv[3])  # message + response
                results.append({
                    "id": conv[0],
                    "customer_id": conv[1],
                    "message": conv[2],
                    "response": conv[3],
                    "channel": conv[4],
                    "similarity": similarity
                })
            
            results.sort(key=lambda x: x['similarity'], reverse=True)
            return results[:n_results]
            
        except Exception as e:
            print(f"❌ Error searching conversations: {e}")
            return []
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics for all collections"""
        cursor = self.conn.cursor()
        stats = {}
        
        tables = ['faqs', 'products', 'conversations', 'knowledge_base']
        for table in tables:
            try:
                cursor.execute(f'SELECT COUNT(*) FROM {table}')
                count = cursor.fetchone()[0]
                stats[table] = {
                    "count": count,
                    "name": table
                }
            except Exception as e:
                stats[table] = {
                    "count": 0,
                    "error": str(e)
                }
        
        return stats
    
    def populate_sample_data(self):
        """Populate vector store with sample data"""
        print("📚 Populating simple vector store with sample data...")
        
        # Sample FAQs
        faqs = [
            ("How do I track my order?", "You can track your order by logging into your account and visiting the 'My Orders' section, or by using the order number we sent you via email.", "order_tracking"),
            ("What is your return policy?", "We offer a 30-day return policy for most items. Items must be unused and in original packaging. Contact our customer service for return authorization.", "returns"),
            ("How long does shipping take?", "Standard shipping takes 3-5 business days. Express shipping takes 1-2 business days. International shipping may take 7-14 days.", "shipping"),
            ("Do you ship internationally?", "Yes, we ship to most countries. International shipping rates and delivery times vary by location.", "shipping"),
            ("How can I contact customer service?", "You can reach our customer service team via phone at 1-800-123-4567, email at support@company.com, or through our live chat.", "support")
        ]
        
        for question, answer, category in faqs:
            self.add_faq(question, answer, category)
        
        # Sample Products
        products = [
            ("Smartphone X1", "Latest smartphone with 128GB storage, 6.7-inch display, and 48MP camera", 699.99, "electronics"),
            ("Wireless Headphones", "Noise-cancelling wireless headphones with 30-hour battery life", 199.99, "electronics"),
            ("Organic Coffee Beans", "Premium organic coffee beans from sustainable farms", 24.99, "food"),
            ("Yoga Mat", "Non-slip yoga mat made from eco-friendly materials", 39.99, "fitness"),
            ("LED Desk Lamp", "Adjustable LED desk lamp with USB charging port", 79.99, "home")
        ]
        
        for name, description, price, category in products:
            self.add_product(name, description, price, category)
        
        # Sample Knowledge Base Articles
        kb_articles = [
            ("Setting Up Your Account", "Learn how to create and configure your account for the best experience.", "account"),
            ("Payment Methods", "We accept all major credit cards, PayPal, and Apple Pay.", "payment"),
            ("Security Best Practices", "Keep your account secure by using strong passwords and enabling two-factor authentication.", "security"),
            ("Troubleshooting Guide", "Common issues and their solutions for a smooth experience.", "support")
        ]
        
        for title, content, category in kb_articles:
            self.add_knowledge_base(title, content, category)
        
        print("✅ Sample data populated successfully!")
    
    def close(self):
        """Close database connection"""
        self.conn.close() 