import chromadb
from sentence_transformers import SentenceTransformer
from pypdf import PdfReader
import io
import sqlite3
import re
from typing import List, Dict, Tuple, Optional
import numpy as np

# Initialize ChromaDB client (persistent storage)
client = chromadb.PersistentClient(path="./chroma_db")

# Available embedding models
AVAILABLE_MODELS = {
    'all-MiniLM-L6-v2': 'Fast and efficient (384 dimensions)',
    'all-mpnet-base-v2': 'High quality (768 dimensions)',
    'paraphrase-multilingual-MiniLM-L12-v2': 'Multilingual support (384 dimensions)',
    'sentence-transformers/all-distilroberta-v1': 'Fast RoBERTa-based (768 dimensions)',
    'sentence-transformers/paraphrase-albert-small-v2': 'Lightweight (768 dimensions)',
    'intfloat/e5-small-v2': 'E5 small model (384 dimensions)',
    'intfloat/e5-base-v2': 'E5 base model (768 dimensions)',
    'BAAI/bge-small-en-v1.5': 'BGE small English (384 dimensions)'
}

# Search algorithms
SEARCH_ALGORITHMS = {
    'similarity': 'Cosine similarity search',
    'hybrid': 'Hybrid semantic + keyword search',
    'keyword': 'Keyword-based search',
    'mmr': 'Maximal Marginal Relevance (diverse results)'
}

# Global embedding model (will be loaded based on user config)
embedding_model = None

def load_embedding_model(model_name: str = 'all-MiniLM-L6-v2'):
    """Load the specified embedding model"""
    global embedding_model
    try:
        embedding_model = SentenceTransformer(model_name)
        return True, f"Loaded model: {model_name}"
    except Exception as e:
        # Fallback to default model
        embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        return False, f"Failed to load {model_name}, using default: {str(e)}"

def get_user_config(user_id: int) -> Dict:
    """Get user's knowledge base configuration"""
    try:
        conn = sqlite3.connect('vidyanti.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM knowledge_base_config WHERE user_id = ?", (user_id,))
        config = cursor.fetchone()
        conn.close()
        
        if config:
            return {
                'embedding_model': config[2],
                'search_algorithm': config[3],
                'chunk_size': config[4],
                'chunk_overlap': config[5],
                'max_results': config[6],
                'similarity_threshold': config[7]
            }
        else:
            # Return default config
            return {
                'embedding_model': 'all-MiniLM-L6-v2',
                'search_algorithm': 'similarity',
                'chunk_size': 1000,
                'chunk_overlap': 200,
                'max_results': 5,
                'similarity_threshold': 0.7
            }
    except Exception as e:
        # Return default config on error
        return {
            'embedding_model': 'all-MiniLM-L6-v2',
            'search_algorithm': 'similarity',
            'chunk_size': 1000,
            'chunk_overlap': 200,
            'max_results': 5,
            'similarity_threshold': 0.7
        }

def save_user_config(user_id: int, config: Dict) -> bool:
    """Save user's knowledge base configuration"""
    try:
        conn = sqlite3.connect('vidyanti.db')
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO knowledge_base_config 
            (user_id, embedding_model, search_algorithm, chunk_size, chunk_overlap, max_results, similarity_threshold, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (user_id, config['embedding_model'], config['search_algorithm'], 
              config['chunk_size'], config['chunk_overlap'], config['max_results'], config['similarity_threshold']))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error saving config: {e}")
        return False

def chunk_text(text: str, chunk_size: int = 1000, chunk_overlap: int = 200) -> List[str]:
    """Split text into overlapping chunks"""
    if len(text) <= chunk_size:
        return [text]
    
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        
        # Try to break at sentence boundaries
        if end < len(text):
            # Look for the last sentence ending within the chunk
            last_period = text.rfind('.', start, end)
            last_exclamation = text.rfind('!', start, end)
            last_question = text.rfind('?', start, end)
            
            sentence_end = max(last_period, last_exclamation, last_question)
            
            if sentence_end > start:
                end = sentence_end + 1
        
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        
        # Move start position with overlap
        start = max(start + 1, end - chunk_overlap)
        
        if start >= len(text):
            break
    
    return chunks

def extract_keywords(text: str, max_keywords: int = 10) -> List[str]:
    """Extract keywords from text using simple frequency analysis"""
    # Simple keyword extraction - remove common words and extract important terms
    stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those'}
    
    # Clean and tokenize text
    words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
    
    # Count word frequency
    word_freq = {}
    for word in words:
        if word not in stop_words:
            word_freq[word] = word_freq.get(word, 0) + 1
    
    # Return top keywords
    sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    return [word for word, freq in sorted_words[:max_keywords]]

def get_user_tags(user_id: int) -> List[Dict]:
    """Get all tags for a user"""
    try:
        conn = sqlite3.connect('vidyanti.db')
        cursor = conn.cursor()
        cursor.execute("SELECT tag_name, color FROM knowledge_tags WHERE user_id = ?", (user_id,))
        tags = cursor.fetchall()
        conn.close()
        return [{"name": tag[0], "color": tag[1]} for tag in tags]
    except Exception as e:
        return []

def add_user_tag(user_id: int, tag_name: str, color: str = "#3b82f6") -> bool:
    """Add a new tag for a user"""
    try:
        conn = sqlite3.connect('vidyanti.db')
        cursor = conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO knowledge_tags (user_id, tag_name, color) VALUES (?, ?, ?)", 
                      (user_id, tag_name.lower(), color))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error adding tag: {e}")
        return False

def process_and_store_pdf(file_bytes, collection_name, document_name, user_id, keywords="", tags="", description="", config=None):
    """Enhanced PDF processing with configurable chunking and keyword tagging"""
    try:
        # Get user configuration
        if config is None:
            config = get_user_config(user_id)
        
        # Load appropriate embedding model
        if embedding_model is None or embedding_model.model_name != config['embedding_model']:
            success, msg = load_embedding_model(config['embedding_model'])
            if not success:
                print(f"Model loading warning: {msg}")
        
        collection = client.get_or_create_collection(name=collection_name)
        
        # Read PDF content
        reader = PdfReader(io.BytesIO(file_bytes))
        full_text = ""
        
        for page in reader.pages:
            text = page.extract_text()
            if text:
                full_text += text + "\n"

        if not full_text.strip():
            return False, "Could not extract text from PDF."
        
        # Extract additional keywords if not provided
        if not keywords:
            auto_keywords = extract_keywords(full_text, max_keywords=15)
            keywords = ", ".join(auto_keywords)
        
        # Chunk the text using configurable chunk size
        text_chunks = chunk_text(full_text, config['chunk_size'], config['chunk_overlap'])
        
        if not text_chunks:
            return False, "No text chunks created from PDF."

        # Generate embeddings for each chunk
        embeddings = embedding_model.encode(text_chunks).tolist()
        
        # Create metadata for each chunk
        doc_ids = []
        metadatas = []
        
        for i, chunk in enumerate(text_chunks):
            chunk_id = f"{document_name}_chunk_{i+1}"
            doc_ids.append(chunk_id)
            
            # Add metadata including keywords and tags
            metadata = {
                "document_name": document_name,
                "chunk_index": i,
                "keywords": keywords,
                "tags": tags,
                "description": description,
                "user_id": str(user_id)
            }
            metadatas.append(metadata)

        # Add to ChromaDB collection
        collection.add(
            embeddings=embeddings,
            documents=text_chunks,
            ids=doc_ids,
            metadatas=metadatas
        )
        
        # Store in database with enhanced fields
        conn = sqlite3.connect('vidyanti.db')
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO knowledge_sources 
            (user_id, collection_name, source_type, source_identifier, status, keywords, tags, description) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, collection_name, "PDF", document_name, "Active", keywords, tags, description))
        conn.commit()
        conn.close()
        
        return True, f"Successfully indexed {len(reader.pages)} pages into {len(text_chunks)} chunks with keywords: {keywords}"
        
    except Exception as e:
        return False, f"An error occurred: {e}"

def query_knowledge_base(collection_name, query_text, user_id, n_results=None, tags_filter=None, keywords_filter=None):
    """Enhanced knowledge base querying with filtering and configurable algorithms"""
    try:
        config = get_user_config(user_id)
        n_results = n_results or config['max_results']
        
        # Load appropriate model if needed
        if embedding_model is None or embedding_model.model_name != config['embedding_model']:
            load_embedding_model(config['embedding_model'])
        
        collection = client.get_collection(name=collection_name)
        
        # Build where clause for filtering
        where_clause = {"user_id": str(user_id)}
        
        if tags_filter:
            # Filter by tags (tags_filter is a list of tag names)
            tag_conditions = []
            for tag in tags_filter:
                tag_conditions.append({"tags": {"$contains": tag}})
            if tag_conditions:
                where_clause["$or"] = tag_conditions
        
        # Perform search based on algorithm
        if config['search_algorithm'] == 'similarity':
            results = collection.query(
                query_texts=[query_text],
                n_results=n_results,
                where=where_clause
            )
        elif config['search_algorithm'] == 'hybrid':
            # Combine semantic and keyword search
            results = collection.query(
                query_texts=[query_text],
                n_results=n_results * 2,  # Get more results for hybrid filtering
                where=where_clause
            )
            # Additional keyword filtering would be applied here
        else:  # Default to similarity
            results = collection.query(
                query_texts=[query_text],
                n_results=n_results,
                where=where_clause
            )
        
        # Process results
        documents = results['documents'][0] if results['documents'] else []
        metadatas = results['metadatas'][0] if results['metadatas'] else []
        distances = results['distances'][0] if results['distances'] else []
        
        # Filter by similarity threshold
        filtered_results = []
        threshold = config['similarity_threshold']
        
        for i, (doc, meta, dist) in enumerate(zip(documents, metadatas, distances)):
            similarity_score = 1 - dist  # Convert distance to similarity
            if similarity_score >= threshold:
                filtered_results.append({
                    'content': doc,
                    'metadata': meta,
                    'similarity': similarity_score
                })
        
        return filtered_results
        
    except Exception as e:
        print(f"Error querying collection: {e}")
        return []

def search_by_keywords(collection_name, keywords, user_id, n_results=5):
    """Search knowledge base using keyword matching"""
    try:
        collection = client.get_collection(name=collection_name)
        
        # Create a keyword-based query
        keyword_query = " ".join(keywords) if isinstance(keywords, list) else keywords
        
        results = collection.query(
            query_texts=[keyword_query],
            n_results=n_results,
            where={"user_id": str(user_id)}
        )
        
        return results['documents'][0] if results['documents'] else []
    except Exception as e:
        print(f"Error in keyword search: {e}")
        return []

def get_all_sources(user_id=None):
    """Get all knowledge sources for a user"""
    try:
        conn = sqlite3.connect('vidyanti.db')
        cursor = conn.cursor()
        if user_id:
            cursor.execute("""
                SELECT id, collection_name, source_type, source_identifier, status, keywords, tags, description, created_at 
                FROM knowledge_sources WHERE user_id = ? ORDER BY created_at DESC
            """, (user_id,))
        else:
            cursor.execute("SELECT * FROM knowledge_sources ORDER BY created_at DESC")
        
        sources = cursor.fetchall()
        conn.close()
        return sources
    except Exception as e:
        print(f"Error getting sources: {e}")
        return []

def delete_source(source_id, user_id=None):
    """Delete a knowledge source and its ChromaDB data"""
    try:
        # Get source info first
        conn = sqlite3.connect('vidyanti.db')
        cursor = conn.cursor()
        cursor.execute("SELECT collection_name, source_identifier FROM knowledge_sources WHERE id = ?", (source_id,))
        source = cursor.fetchone()
        
        if source:
            collection_name, doc_name = source[0], source[1]
            
            # Delete from ChromaDB
            try:
                collection = client.get_collection(name=collection_name)
                # Delete all chunks related to this document
                all_ids = collection.get()['ids']
                doc_ids = [id for id in all_ids if id.startswith(f"{doc_name}_")]
                if doc_ids:
                    collection.delete(ids=doc_ids)
            except Exception as e:
                print(f"Warning: Could not delete from ChromaDB: {e}")
            
            # Delete from database
            cursor.execute("DELETE FROM knowledge_sources WHERE id = ?", (source_id,))
            conn.commit()
            
        conn.close()
        return True
    except Exception as e:
        print(f"Error deleting source: {e}")
        return False

def process_website_content(url, collection_name, user_id, keywords="", tags="", description=""):
    """Process website content and store in knowledge base"""
    try:
        # Placeholder for web scraping functionality
        # In a full implementation, this would:
        # 1. Scrape the website content
        # 2. Clean and chunk the text
        # 3. Create embeddings
        # 4. Store in ChromaDB with metadata
        return True, "Website processing not yet implemented"
    except Exception as e:
        return False, f"Error processing website: {e}"

# Initialize embedding model with default
load_embedding_model()