#!/usr/bin/env python3
"""
Simple Vector Database Test for D2C Platform
Tests SQLite-based similarity search
"""

import os
from d2c.data.simple_vector_store import SimpleVectorStore

def test_simple_vector_store():
    """Test simple vector store functionality"""
    print("🔍 Testing Simple Vector Database System...")
    
    # Initialize vector store
    vector_store = SimpleVectorStore("./test_simple_vector_db.sqlite")
    
    # Test 1: Populate sample data
    print("\n📚 Test 1: Populating sample data...")
    vector_store.populate_sample_data()
    
    # Test 2: Search FAQs
    print("\n🔍 Test 2: Searching FAQs...")
    faq_results = vector_store.search_faq("How do I track my order?")
    print(f"   Found {len(faq_results)} FAQ results")
    for result in faq_results:
        print(f"   - {result['question']} (similarity: {result['similarity']:.3f})")
    
    # Test 3: Search Products
    print("\n🛍️ Test 3: Searching Products...")
    product_results = vector_store.search_products("smartphone")
    print(f"   Found {len(product_results)} product results")
    for result in product_results:
        print(f"   - {result['name']} (${result['price']}, similarity: {result['similarity']:.3f})")
    
    # Test 4: Search Knowledge Base
    print("\n📖 Test 4: Searching Knowledge Base...")
    kb_results = vector_store.search_knowledge_base("account setup")
    print(f"   Found {len(kb_results)} KB results")
    for result in kb_results:
        print(f"   - {result['title']} (similarity: {result['similarity']:.3f})")
    
    # Test 5: Add conversation
    print("\n💬 Test 5: Adding conversation...")
    conv_id = vector_store.add_conversation(
        customer_id="test_user_123",
        message="I need help with my order",
        response="I'll help you track your order. Can you provide your order number?",
        channel="whatsapp"
    )
    print(f"   Added conversation: {conv_id}")
    
    # Test 6: Search conversations
    print("\n🔍 Test 6: Searching conversations...")
    conv_results = vector_store.search_conversations("order help", customer_id="test_user_123")
    print(f"   Found {len(conv_results)} conversation results")
    for result in conv_results:
        print(f"   - {result['message']} (similarity: {result['similarity']:.3f})")
    
    # Test 7: Get collection stats
    print("\n📊 Test 7: Collection statistics...")
    stats = vector_store.get_collection_stats()
    for collection_name, stat in stats.items():
        print(f"   {collection_name}: {stat['count']} items")
    
    # Test 8: Add custom FAQ
    print("\n➕ Test 8: Adding custom FAQ...")
    custom_faq_id = vector_store.add_faq(
        question="What are your business hours?",
        answer="We're open Monday to Friday, 9 AM to 6 PM EST. Weekend support is available via email.",
        category="support"
    )
    print(f"   Added custom FAQ: {custom_faq_id}")
    
    # Test 9: Search custom FAQ
    print("\n🔍 Test 9: Searching custom FAQ...")
    custom_results = vector_store.search_faq("business hours")
    print(f"   Found {len(custom_results)} results for business hours")
    for result in custom_results:
        print(f"   - {result['question']} (similarity: {result['similarity']:.3f})")
    
    # Close database
    vector_store.close()
    
    print("\n✅ Simple Vector Database tests completed successfully!")
    return True

def test_similarity_search():
    """Test similarity search with different queries"""
    print("\n🧠 Testing Similarity Search...")
    
    vector_store = SimpleVectorStore("./test_simple_vector_db.sqlite")
    
    # Test different types of queries
    test_queries = [
        "order tracking",
        "return policy", 
        "shipping time",
        "customer service",
        "payment methods",
        "account security"
    ]
    
    for query in test_queries:
        print(f"\n🔍 Query: '{query}'")
        
        # Search FAQs
        faq_results = vector_store.search_faq(query, n_results=3)
        print(f"   FAQ results: {len(faq_results)}")
        if faq_results:
            best_match = faq_results[0]
            print(f"   Best match: {best_match['question']} (similarity: {best_match['similarity']:.3f})")
        
        # Search Products
        product_results = vector_store.search_products(query, n_results=3)
        print(f"   Product results: {len(product_results)}")
        if product_results:
            best_match = product_results[0]
            print(f"   Best match: {best_match['name']} (similarity: {best_match['similarity']:.3f})")
        
        # Search KB
        kb_results = vector_store.search_knowledge_base(query, n_results=3)
        print(f"   KB results: {len(kb_results)}")
        if kb_results:
            best_match = kb_results[0]
            print(f"   Best match: {best_match['title']} (similarity: {best_match['similarity']:.3f})")
    
    vector_store.close()
    print("\n✅ Similarity search tests completed!")

if __name__ == "__main__":
    try:
        test_simple_vector_store()
        test_similarity_search()
        print("\n🎉 All simple vector database tests passed!")
    except Exception as e:
        print(f"\n❌ Simple vector database test failed: {e}")
        import traceback
        traceback.print_exc() 