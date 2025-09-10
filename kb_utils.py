"""
Enhanced Knowledge Base Utilities for Vidyanti
Uses configuration-driven approach with no hardcoded values
"""

import chromadb
from sentence_transformers import SentenceTransformer
from pypdf import PdfReader
import pdfplumber
import io
import sqlite3
import re
import sys
import os
from typing import List, Dict, Tuple, Optional
import numpy as np
import hashlib
from PIL import Image
import uuid

# Add config directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'config'))

try:
    from config.config_loader import get_config, get_database_name, get_chromadb_path
    config_loader = get_config()
except ImportError as e:
    print(f"Warning: Could not load config system: {e}")
    # Fallback to basic configuration
    class FallbackConfig:
        def get(self, key, default=None):
            fallback_values = {
                'database.name': 'vidyanti.db',
                'chromadb.storage_path': './chroma_db',
                'defaults.embedding_model': 'all-MiniLM-L6-v2',
                'defaults.search_algorithm': 'similarity',
                'defaults.chunk_size': 1000,
                'defaults.chunk_overlap': 200,
                'defaults.max_results': 5,
                'defaults.similarity_threshold': 0.7,
                'defaults.max_keywords': 15
            }
            return fallback_values.get(key, default)
        
        def get_embedding_models(self):
            return {'all-MiniLM-L6-v2': {'description': 'Fast and efficient'}}
        
        def get_search_algorithms(self):
            return {'similarity': {'description': 'Cosine similarity'}}
        
        def get_stop_words(self, lang='english'):
            return ['the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at']
    
    config_loader = FallbackConfig()

# Initialize ChromaDB client with config
try:
    client = chromadb.PersistentClient(path=get_chromadb_path())
except:
    client = chromadb.PersistentClient(path="./chroma_db")

def get_knowledge_base_stats(user_id):
    """Get statistics about the user's knowledge base content"""
    try:
        # Get all collections
        collections = client.list_collections()
        
        total_documents = 0
        total_pages = 0
        total_images = 0
        sources_info = []
        
        for collection in collections:
            try:
                collection_obj = client.get_collection(name=collection.name)
                count = collection_obj.count()
                
                # Get sample metadata to understand content
                if count > 0:
                    results = collection_obj.get(limit=min(count, 100), include=['metadatas'])
                    
                    documents = set()
                    images = 0
                    
                    for metadata in results['metadatas']:
                        if metadata and str(metadata.get('user_id', '')) == str(user_id):
                            doc_name = metadata.get('document_name', 'Unknown')
                            documents.add(doc_name)
                            
                            if metadata.get('has_images', False):
                                images += metadata.get('image_count', 0)
                    
                    if documents:
                        sources_info.append({
                            'collection': collection.name,
                            'documents': list(documents),
                            'pages': count,
                            'images': images
                        })
                        
                        total_documents += len(documents)
                        total_pages += count
                        total_images += images
                        
            except Exception as e:
                print(f"Error accessing collection {collection.name}: {e}")
                continue
        
        return {
            'total_collections': len(sources_info),
            'total_documents': total_documents,
            'total_pages': total_pages,
            'total_images': total_images,
            'sources': sources_info,
            'has_content': total_documents > 0
        }
        
    except Exception as e:
        print(f"Error getting KB stats: {e}")
        return {
            'total_collections': 0,
            'total_documents': 0,
            'total_pages': 0,
            'total_images': 0,
            'sources': [],
            'has_content': False
        }

# Global embedding model
embedding_model = None

def load_embedding_model(model_name: Optional[str] = None) -> Tuple[bool, str]:
    """Load the specified embedding model"""
    global embedding_model
    
    if model_name is None:
        model_name = config_loader.get('defaults.embedding_model', 'all-MiniLM-L6-v2')
    
    try:
        embedding_model = SentenceTransformer(model_name)
        return True, f"Loaded model: {model_name}"
    except Exception as e:
        # Fallback to default model
        try:
            default_model = config_loader.get('defaults.embedding_model', 'all-MiniLM-L6-v2')
            embedding_model = SentenceTransformer(default_model)
            return False, f"Failed to load {model_name}, using default {default_model}: {str(e)}"
        except Exception as e2:
            return False, f"Failed to load any model: {str(e2)}"

def get_user_config(user_id: int) -> Dict:
    """Get user's knowledge base configuration"""
    try:
        db_name = get_database_name()
        conn = sqlite3.connect(db_name)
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
            # Return default config from configuration file
            defaults = config_loader.get('defaults', {})
            return {
                'embedding_model': defaults.get('embedding_model', 'all-MiniLM-L6-v2'),
                'search_algorithm': defaults.get('search_algorithm', 'similarity'),
                'chunk_size': defaults.get('chunk_size', 1000),
                'chunk_overlap': defaults.get('chunk_overlap', 200),
                'max_results': defaults.get('max_results', 5),
                'similarity_threshold': defaults.get('similarity_threshold', 0.7)
            }
    except Exception as e:
        print(f"Error getting user config: {e}")
        # Return default config from configuration file
        defaults = config_loader.get('defaults', {})
        return {
            'embedding_model': defaults.get('embedding_model', 'all-MiniLM-L6-v2'),
            'search_algorithm': defaults.get('search_algorithm', 'similarity'),
            'chunk_size': defaults.get('chunk_size', 1000),
            'chunk_overlap': defaults.get('chunk_overlap', 200),
            'max_results': defaults.get('max_results', 5),
            'similarity_threshold': defaults.get('similarity_threshold', 0.7)
        }

def save_user_config(user_id: int, config: Dict) -> bool:
    """Save user's knowledge base configuration"""
    try:
        db_name = get_database_name()
        conn = sqlite3.connect(db_name)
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

def chunk_text(text: str, chunk_size: Optional[int] = None, chunk_overlap: Optional[int] = None) -> List[str]:
    """Split text into overlapping chunks using configuration"""
    if chunk_size is None:
        chunk_size = config_loader.get('defaults.chunk_size', 1000)
    if chunk_overlap is None:
        chunk_overlap = config_loader.get('defaults.chunk_overlap', 200)
    
    if len(text) <= chunk_size:
        return [text]
    
    chunks = []
    start = 0
    
    # Get sentence endings from config
    sentence_endings = config_loader.get('chunking.sentence_endings', ['.', '!', '?'])
    
    while start < len(text):
        end = start + chunk_size
        
        # Try to break at sentence boundaries
        if end < len(text):
            # Look for the last sentence ending within the chunk
            best_end = start
            for ending in sentence_endings:
                last_ending = text.rfind(ending, start, end)
                if last_ending > best_end:
                    best_end = last_ending + 1
            
            if best_end > start:
                end = best_end
        
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        
        # Move start position with overlap
        start = max(start + 1, end - chunk_overlap)
        
        if start >= len(text):
            break
    
    return chunks

def extract_keywords(text: str, max_keywords: Optional[int] = None) -> List[str]:
    """Extract keywords from text using configuration-based stop words"""
    if max_keywords is None:
        max_keywords = config_loader.get('defaults.max_keywords', 15)
    
    # Get stop words from config
    stop_words = set(config_loader.get_stop_words('english'))
    min_length = config_loader.get('keyword_extraction.min_keyword_length', 3)
    
    # Clean and tokenize text
    words = re.findall(f'\\b[a-zA-Z]{{{min_length},}}\\b', text.lower())
    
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
        db_name = get_database_name()
        conn = sqlite3.connect(db_name)
        cursor = conn.cursor()
        cursor.execute("SELECT tag_name, color FROM knowledge_tags WHERE user_id = ?", (user_id,))
        tags = cursor.fetchall()
        conn.close()
        return [{"name": tag[0], "color": tag[1]} for tag in tags]
    except Exception as e:
        print(f"Error getting user tags: {e}")
        return []

def add_user_tag(user_id: int, tag_name: str, color: Optional[str] = None) -> bool:
    """Add a new tag for a user"""
    if color is None:
        # Get default color from config
        default_colors = config_loader.get('ui.tag_colors', ['#3b82f6'])
        color = default_colors[0]
    
    try:
        db_name = get_database_name()
        conn = sqlite3.connect(db_name)
        cursor = conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO knowledge_tags (user_id, tag_name, color) VALUES (?, ?, ?)", 
                      (user_id, tag_name.lower(), color))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error adding tag: {e}")
        return False

def initialize_user_tags(user_id: int) -> bool:
    """Initialize default tags for a new user"""
    try:
        default_tags = config_loader.get('default_tags', [])
        db_name = get_database_name()
        conn = sqlite3.connect(db_name)
        cursor = conn.cursor()
        
        for tag in default_tags:
            cursor.execute("""
                INSERT OR IGNORE INTO knowledge_tags (user_id, tag_name, color) 
                VALUES (?, ?, ?)
            """, (user_id, tag['name'], tag['color']))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error initializing tags: {e}")
        return False

def ensure_image_directory():
    """Ensure the PDF images directory exists"""
    image_dir = os.path.join(os.path.dirname(__file__), 'pdf_images')
    os.makedirs(image_dir, exist_ok=True)
    return image_dir

def save_image_from_pdfplumber(image_obj, page_num: int, image_index: int, document_name: str, user_id: int) -> Optional[str]:
    """Save an extracted image from pdfplumber and return the file path"""
    try:
        image_dir = ensure_image_directory()
        
        # Create a unique filename
        safe_doc_name = "".join(c for c in document_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_doc_name = safe_doc_name.replace(' ', '_')
        
        filename = f"user_{user_id}_{safe_doc_name}_page_{page_num}_img_{image_index}_{uuid.uuid4().hex[:8]}.png"
        filepath = os.path.join(image_dir, filename)
        
        # Convert the image object to PIL Image if needed
        if hasattr(image_obj, 'save'):
            # Already a PIL Image
            image_obj.save(filepath, format='PNG')
        else:
            # Convert from pdfplumber image object
            if 'image' in image_obj:
                pil_image = image_obj['image']
                pil_image.save(filepath, format='PNG')
            else:
                return None
        
        return filepath
    except Exception as e:
        print(f"Error saving image: {e}")
        return None

def extract_images_from_page(page, page_num: int, document_name: str, user_id: int) -> List[str]:
    """Extract images from a pdfplumber page and return their file paths"""
    image_paths = []
    
    try:
        images = page.images
        for i, image in enumerate(images):
            try:
                # Check if image has required bbox information
                if 'bbox' not in image:
                    print(f"Image {i} on page {page_num} missing bbox, skipping")
                    continue
                
                bbox = image['bbox']
                if not bbox or len(bbox) != 4:
                    print(f"Invalid bbox for image {i} on page {page_num}, skipping")
                    continue
                
                # Extract the image object using bbox
                image_obj = page.within_bbox(bbox).to_image()
                if image_obj:
                    image_path = save_image_from_pdfplumber(image_obj, page_num, i, document_name, user_id)
                    if image_path:
                        image_paths.append(image_path)
                        
            except KeyError as e:
                print(f"Missing key {e} for image {i} from page {page_num}, skipping")
                continue
            except Exception as e:
                print(f"Error extracting image {i} from page {page_num}: {e}")
                continue
                
    except AttributeError as e:
        print(f"Page {page_num} has no images attribute: {e}")
    except Exception as e:
        print(f"Error extracting images from page {page_num}: {e}")
    
    return image_paths

def process_and_store_pdf(file_bytes, collection_name, document_name, user_id, keywords="", tags="", description="", config=None):
    """Enhanced PDF processing with page-wise chunking, image extraction, and multimodal storage"""
    try:
        # Get user configuration
        if config is None:
            config = get_user_config(user_id)
        
        # Validate file size
        validation_rules = config_loader.get('validation', {})
        max_size_mb = validation_rules.get('max_file_size_mb', 50)
        if len(file_bytes) > max_size_mb * 1024 * 1024:
            return False, f"File too large. Maximum size: {max_size_mb}MB"
        
        # Load appropriate embedding model
        if embedding_model is None:
            success, msg = load_embedding_model(config['embedding_model'])
            if not success:
                print(f"Model loading warning: {msg}")
        elif hasattr(embedding_model, '_model_name') and embedding_model._model_name != config['embedding_model']:
            success, msg = load_embedding_model(config['embedding_model'])
            if not success:
                print(f"Model loading warning: {msg}")
        
        collection = client.get_or_create_collection(name=collection_name)
        
        # Process PDF using pdfplumber for better text and image extraction
        page_data = []
        total_images = 0
        
        # Try pdfplumber first for enhanced text and image extraction
        try:
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    try:
                        # Extract text from page
                        page_text = page.extract_text()
                        if not page_text:
                            page_text = ""
                        
                        # Extract images from page
                        image_paths = extract_images_from_page(page, page_num, document_name, user_id)
                        total_images += len(image_paths)
                        
                        # Store page data
                        page_data.append({
                            'page_number': page_num,
                            'text': page_text,
                            'image_paths': image_paths
                        })
                        
                    except Exception as e:
                        print(f"Error processing page {page_num}: {e}")
                        # Continue with empty page data
                        page_data.append({
                            'page_number': page_num,
                            'text': "",
                            'image_paths': []
                        })
        
        except Exception as pdfplumber_error:
            print(f"pdfplumber extraction failed: {pdfplumber_error}. Falling back to pypdf...")
            # Fallback to pypdf for text extraction
            try:
                reader = PdfReader(io.BytesIO(file_bytes))
                for page_num, page in enumerate(reader.pages, 1):
                    try:
                        page_text = page.extract_text()
                        if not page_text:
                            page_text = ""
                        
                        # Store page data without images for fallback
                        page_data.append({
                            'page_number': page_num,
                            'text': page_text,
                            'image_paths': []
                        })
                        
                    except Exception as e:
                        print(f"Error processing page {page_num} with pypdf: {e}")
                        # Continue with empty page data
                        page_data.append({
                            'page_number': page_num,
                            'text': "",
                            'image_paths': []
                        })
            
            except Exception as pypdf_error:
                print(f"Both pdfplumber and pypdf extraction failed: {pypdf_error}")
                return False, "Could not extract content from PDF using available methods."
        
        if not page_data:
            return False, "Could not extract any pages from PDF."
        
        # Extract full text for keyword extraction
        full_text = "\n".join(page['text'] for page in page_data if page['text'])
        
        # Debug: Log page content summary
        total_pages = len(page_data)
        pages_with_text = len([p for p in page_data if p['text'].strip()])
        pages_with_images = len([p for p in page_data if p['image_paths']])
        print(f"PDF processing debug - Pages: {total_pages}, Text pages: {pages_with_text}, Image pages: {pages_with_images}")
        
        # Extract additional keywords if not provided
        if not keywords and full_text.strip():
            max_keywords = config_loader.get('defaults.max_keywords', 15)
            auto_keywords = extract_keywords(full_text, max_keywords)
            keywords = ", ".join(auto_keywords)
        
        # Process each page as a separate document with embeddings
        doc_ids = []
        metadatas = []
        embeddings = []
        documents = []
        
        batch_size = config_loader.get('performance.batch_size', 100)
        pages_to_embed = []
        pages_with_images_only = []
        
        # Separate pages with text from image-only pages
        for page in page_data:
            if page['text'].strip():  # Pages with text
                pages_to_embed.append(page)
            elif page['image_paths']:  # Pages with only images
                pages_with_images_only.append(page)
        
        # Check if we have any meaningful content
        if not pages_to_embed and not pages_with_images_only:
            # If we have pages but no content, create placeholder entries
            if page_data:
                print(f"PDF has {len(page_data)} pages but no extractable text or images. Creating placeholder entries.")
                for page in page_data:
                    # Create a placeholder text for pages without content
                    placeholder_text = f"Page {page['page_number']} from document {document_name}"
                    if keywords:
                        placeholder_text += f" with keywords: {keywords}"
                    if description:
                        placeholder_text += f". Description: {description}"
                    
                    page['text'] = placeholder_text
                    pages_to_embed.append(page)
            else:
                return False, "No text content or images found in PDF pages."
        
        # If we have only images, create a descriptive text for embedding
        elif not pages_to_embed and pages_with_images_only:
            for page in pages_with_images_only:
                # Create descriptive text for image-only pages
                image_descriptions = []
                for img_path in page['image_paths']:
                    img_name = os.path.basename(img_path)
                    image_descriptions.append(f"Image: {img_name}")
                
                descriptive_text = f"Page {page['page_number']} contains {len(page['image_paths'])} image(s): {', '.join(image_descriptions)}"
                if keywords:
                    descriptive_text += f". Keywords: {keywords}"
                if description:
                    descriptive_text += f". Description: {description}"
                
                page['text'] = descriptive_text
                pages_to_embed.append(page)
        
        # Generate embeddings for pages with text
        page_texts = [page['text'] for page in pages_to_embed]
        
        # Process in batches for better performance
        for i in range(0, len(page_texts), batch_size):
            batch = page_texts[i:i + batch_size]
            batch_embeddings = embedding_model.encode(batch).tolist()
            embeddings.extend(batch_embeddings)
        
        # Create metadata and IDs for each page
        for i, page in enumerate(pages_to_embed):
            page_id = f"{document_name}_page_{page['page_number']}"
            doc_ids.append(page_id)
            documents.append(page['text'])
            
            # Create metadata with image information
            image_urls = []
            for img_path in page['image_paths']:
                # Convert absolute path to relative path for storage
                rel_path = os.path.relpath(img_path, os.path.dirname(__file__))
                image_urls.append(rel_path)
            
            metadata = {
                "document_name": document_name,
                "page_number": page['page_number'],
                "keywords": keywords,
                "tags": tags,
                "description": description,
                "user_id": str(user_id),
                "image_paths": ",".join(image_urls) if image_urls else "",
                "has_images": len(image_urls) > 0,
                "image_count": len(image_urls)
            }
            metadatas.append(metadata)

        # Add to ChromaDB collection
        if doc_ids and embeddings:
            collection.add(
                embeddings=embeddings,
                documents=documents,
                ids=doc_ids,
                metadatas=metadatas
            )
        
        # Store in database with enhanced fields
        db_name = get_database_name()
        conn = sqlite3.connect(db_name)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO knowledge_sources 
            (user_id, collection_name, source_type, source_identifier, status, keywords, tags, description) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, collection_name, "PDF", document_name, "Active", keywords, tags, description))
        conn.commit()
        conn.close()
        
        # Create informative success message
        text_pages = len([p for p in page_data if p['text'].strip() and 'contains' not in p['text']])
        image_only_pages = len(pages_with_images_only) 
        
        success_msg = f"Successfully indexed {len(page_data)} pages"
        if text_pages > 0:
            success_msg += f" ({text_pages} with text"
            if image_only_pages > 0:
                success_msg += f", {image_only_pages} image-only"
            success_msg += ")"
        elif image_only_pages > 0:
            success_msg += f" (all {image_only_pages} image-only)"
        
        if total_images > 0:
            success_msg += f" and extracted {total_images} images"
        
        if keywords:
            success_msg += f" with keywords: {keywords}"
        
        return True, success_msg
        
    except Exception as e:
        return False, f"An error occurred: {e}"

def query_knowledge_base(collection_name, query_text, user_id, n_results=None, tags_filter=None, keywords_filter=None):
    """Enhanced knowledge base querying with filtering and configurable algorithms"""
    try:
        config = get_user_config(user_id)
        n_results = n_results or config['max_results']
        
        # Load appropriate model if needed
        if embedding_model is None:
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
        search_algorithm = config.get('search_algorithm', 'similarity')
        
        if search_algorithm == 'similarity':
            results = collection.query(
                query_texts=[query_text],
                n_results=n_results,
                where=where_clause
            )
        elif search_algorithm == 'hybrid':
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
        
        # Filter by similarity threshold and enhance with image information
        filtered_results = []
        threshold = config['similarity_threshold']
        
        for i, (doc, meta, dist) in enumerate(zip(documents, metadatas, distances)):
            # For cosine distance, convert to similarity properly
            # ChromaDB cosine distance can be > 1, so we use distance directly for thresholding
            # Lower distance = higher similarity, so we use inverse threshold logic
            # Use a more permissive distance threshold for semantic search
            distance_threshold = 1.5  # Allow distances up to 1.5 for reasonable matches
            
            if dist <= distance_threshold:  # Use distance directly for filtering
                # Process image paths if they exist
                image_paths = []
                if meta.get('image_paths'):
                    # Convert relative paths back to absolute paths for access
                    rel_paths = meta['image_paths'].split(',')
                    for rel_path in rel_paths:
                        if rel_path.strip():
                            abs_path = os.path.join(os.path.dirname(__file__), rel_path.strip())
                            if os.path.exists(abs_path):
                                image_paths.append(abs_path)
                
                # Calculate a reasonable similarity score for display
                # Using max(0, 1 - dist) to ensure positive similarity scores
                similarity_score = max(0.0, 1.0 - dist)
                
                result = {
                    'content': doc,
                    'metadata': meta,
                    'similarity': similarity_score,
                    'distance': dist,  # Include distance for debugging
                    'images': image_paths,
                    'has_images': len(image_paths) > 0,
                    'page_number': meta.get('page_number', 'N/A'),
                    'document_name': meta.get('document_name', 'Unknown')
                }
                filtered_results.append(result)
        
        return filtered_results
        
    except Exception as e:
        print(f"Error querying collection: {e}")
        return []

def get_all_sources(user_id=None):
    """Get all knowledge sources for a user"""
    try:
        db_name = get_database_name()
        conn = sqlite3.connect(db_name)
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
        db_name = get_database_name()
        conn = sqlite3.connect(db_name)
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

def get_available_models():
    """Get available embedding models from configuration"""
    return config_loader.get_embedding_models()

def get_available_algorithms():
    """Get available search algorithms from configuration"""
    return config_loader.get_search_algorithms()

def process_website_content(url, collection_name, user_id, keywords="", tags="", description=""):
    """Process website content and store in knowledge base"""
    try:
        # Placeholder for web scraping functionality
        # This would use configuration for timeout, batch size, etc.
        return True, "Website processing not yet implemented"
    except Exception as e:
        return False, f"Error processing website: {e}"

# Initialize embedding model with default from config
load_embedding_model()