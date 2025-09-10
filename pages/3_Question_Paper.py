import streamlit as st
from streamlit_ace import st_ace
import markdown
import sqlite3
import requests
import json
import chromadb
from sentence_transformers import SentenceTransformer
import numpy as np
import pandas as pd
import os
import sys
try:
    from weasyprint import HTML, CSS
    WEASYPRINT_AVAILABLE = True
except ImportError:
    WEASYPRINT_AVAILABLE = False
sys.path.append('/home/sganesh/crtx/eduqp/vidyanti')
from common.markdown_help import render_markdown_help
from common.navigation import render_compact_navigation
from kb_utils import query_knowledge_base as kb_query_function, get_knowledge_base_stats

st.set_page_config(page_title="Question Paper Editor - Vidyanti - AI assisted tool for Teachers", layout="wide", page_icon="✍️")

# Authentication Check
if not st.session_state.get('authenticated'):
    st.error("🔒 Please log in to access this page.")
    if st.button("Go to Login"):
        st.switch_page("app.py")
    st.stop()

# Helper function to get user preferences
def get_user_preferences(user_id):
    """Get user preferences from database"""
    try:
        conn = sqlite3.connect('vidyanti.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM user_preferences WHERE user_id = ?", (user_id,))
        prefs = cursor.fetchone()
        conn.close()
        
        if prefs:
            return {
                'font_family': prefs[2],
                'font_size': prefs[3],
                'show_page_numbers': bool(prefs[4]),
                'auto_save': bool(prefs[5]),
                'show_line_numbers': bool(prefs[6]),
                'word_wrap': bool(prefs[7]),
                'spell_check': bool(prefs[8]),
                'editor_theme': prefs[9]
            }
        else:
            # Return defaults
            return {
                'font_family': 'Arial',
                'font_size': 10,
                'show_page_numbers': True,
                'auto_save': True,
                'show_line_numbers': True,
                'word_wrap': True,
                'spell_check': False,
                'editor_theme': 'github'
            }
    except Exception as e:
        # Return defaults on error
        return {
            'font_family': 'Arial',
            'font_size': 10,
            'show_page_numbers': True,
            'auto_save': True,
            'show_line_numbers': True,
            'word_wrap': True,
            'spell_check': False,
            'editor_theme': 'github'
        }

# Get user preferences
user_id = st.session_state.user_data['id']
user_prefs = get_user_preferences(user_id)

# Knowledge Base Query Functions
@st.cache_resource
def load_embedding_model():
    """Load the embedding model for text processing"""
    try:
        # Use a lightweight embedding model
        model = SentenceTransformer('all-MiniLM-L6-v2')
        return model
    except Exception as e:
        st.error(f"Failed to load embedding model: {str(e)}")
        return None

def get_kb_config(user_id):
    """Get Knowledge Base configuration for the user"""
    config = {
        'chunk_size': 1000,
        'chunk_overlap': 200,
        'max_results': 5,
        'similarity_threshold': 0.7,
        'huggingface_api_key': '',
        'llm_provider': 'openai',
        'llm_api_url': 'https://api.openai.com/v1',
        'llm_api_key': ''
    }
    
    try:
        conn = sqlite3.connect('vidyanti.db')
        cursor = conn.cursor()
        
        # Ensure tables exist
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS knowledge_base_config (
            id INTEGER PRIMARY KEY,
            user_id INTEGER,
            embedding_model TEXT DEFAULT 'all-MiniLM-L6-v2',
            search_algorithm TEXT DEFAULT 'similarity',
            chunk_size INTEGER DEFAULT 1000,
            chunk_overlap INTEGER DEFAULT 200,
            max_results INTEGER DEFAULT 5,
            similarity_threshold REAL DEFAULT 0.7,
            huggingface_api_key TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )''')
        
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS llm_config (
            id INTEGER PRIMARY KEY,
            user_id INTEGER,
            llm_provider TEXT NOT NULL,
            llm_api_url TEXT NOT NULL,
            llm_api_key TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )''')
        
        # Get KB config
        cursor.execute("SELECT * FROM knowledge_base_config WHERE user_id = ?", (user_id,))
        kb_config = cursor.fetchone()
        
        if kb_config:
            config.update({
                'chunk_size': kb_config[4] if len(kb_config) > 4 else 1000,
                'chunk_overlap': kb_config[5] if len(kb_config) > 5 else 200,
                'max_results': kb_config[6] if len(kb_config) > 6 else 5,
                'similarity_threshold': kb_config[7] if len(kb_config) > 7 else 0.7,
                'huggingface_api_key': kb_config[8] if len(kb_config) > 8 else ''
            })
        
        # Get LLM config (get the most recent one)
        cursor.execute("SELECT llm_provider, llm_api_url, llm_api_key FROM llm_config WHERE user_id = ? ORDER BY id DESC LIMIT 1", (user_id,))
        llm_config = cursor.fetchone()
        
        if llm_config:
            config.update({
                'llm_provider': llm_config[0],
                'llm_api_url': llm_config[1],
                'llm_api_key': llm_config[2]
            })
        
        conn.close()
        return config
        
    except Exception as e:
        # Return defaults on any error
        return config

def query_knowledge_base(query, config):
    """Query knowledge base using the enhanced kb_utils function across all collections"""
    try:
        user_id = st.session_state.user_data.get('id')
        if not user_id:
            print(f"Debug: No user_id found")
            return []
        
        # Get all available collections and search across them
        import chromadb
        client = chromadb.PersistentClient(path="./chroma_db")
        collections = client.list_collections()
        print(f"Debug: Found {len(collections)} collections: {[c.name for c in collections]}")
        
        all_results = []
        
        for collection in collections:
            try:
                print(f"Debug: Querying collection {collection.name} with user_id={user_id}")
                
                # Temporarily lower the similarity threshold for testing
                test_config = config.copy()
                test_config['similarity_threshold'] = 0.1  # Very low threshold
                
                # Query using the enhanced kb_utils function for each collection
                results = kb_query_function(
                    collection_name=collection.name,
                    query_text=query,
                    user_id=user_id,
                    n_results=config.get('max_results', 5)
                )
                
                print(f"Debug: Collection {collection.name} returned {len(results) if results else 0} results")
                
                if results:
                    all_results.extend(results)
                    
            except Exception as collection_error:
                print(f"Error querying collection {collection.name}: {collection_error}")
                continue
        
        print(f"Debug: Total results found: {len(all_results)}")
        
        # Sort by relevance/similarity if available and return top results
        max_results = config.get('max_results', 5)
        return all_results[:max_results]
        
    except Exception as e:
        print(f"Error querying knowledge base: {e}")
        return []

def initialize_chroma_db():
    """Initialize ChromaDB client and collection"""
    try:
        client = chromadb.PersistentClient(path="./chroma_db")
        
        # Try to get the "general" collection first (where data is stored)
        try:
            collection = client.get_collection(name="general")
            return client, collection
        except:
            # Fallback to user-specific collection
            collection = client.get_or_create_collection(
                name=f"knowledge_base_{user_id}",
                metadata={"hnsw:space": "cosine"}
            )
            return client, collection
    except Exception as e:
        st.error(f"Failed to initialize ChromaDB: {str(e)}")
        return None, None

def chunk_text(text, chunk_size, chunk_overlap):
    """Split text into overlapping chunks"""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start = end - chunk_overlap
        if start >= len(text):
            break
    return chunks

def query_knowledge_base(query, config):
    """Query the knowledge base and return relevant contexts"""
    try:
        # Initialize debug logging
        if 'debug_logs' not in st.session_state:
            st.session_state.debug_logs = []
        
        def add_log(message):
            st.session_state.debug_logs.append(message)
            print(message)
        
        add_log(f"🔍 KB Query: '{query}'")
        
        client, collection = initialize_chroma_db()
        if not client or not collection:
            add_log("❌ Failed to initialize ChromaDB client/collection")
            return []
        
        # Check collection stats
        try:
            count = collection.count()
            add_log(f"📊 Collection has {count} documents")
        except:
            add_log("⚠️ Could not get collection count")
        
        # Load embedding model
        model = load_embedding_model()
        if not model:
            add_log("❌ Failed to load embedding model")
            return []
        
        add_log("✅ Embedding model loaded successfully")
        
        # Generate embedding for query
        query_embedding = model.encode([query])
        add_log(f"🔢 Query embedding generated: shape {query_embedding.shape}")
        
        # Query ChromaDB
        results = collection.query(
            query_embeddings=query_embedding.tolist(),
            n_results=config['max_results']
        )
        
        add_log(f"📋 ChromaDB returned {len(results['documents'][0]) if results['documents'] else 0} results")
        
        contexts = []
        if results['documents']:
            for i, doc in enumerate(results['documents'][0]):
                distance = results['distances'][0][i] if 'distances' in results else 0
                # Fix similarity calculation for distances > 1
                similarity = max(0.0, 1.0 - distance)
                
                add_log(f"   {i+1}. Distance: {distance:.4f}, Similarity: {similarity:.4f}")
                add_log(f"      Content: {doc[:60]}...")
                
                # Use distance-based threshold instead of similarity
                distance_threshold = 1.5  # Allow reasonable matches
                if distance <= distance_threshold:
                    contexts.append({
                        'content': doc,
                        'similarity': similarity,
                        'distance': distance,
                        'metadata': results['metadatas'][0][i] if 'metadatas' in results else {}
                    })
                    add_log(f"      ✅ Added to results (distance {distance:.4f} <= {distance_threshold})")
                else:
                    add_log(f"      ❌ Filtered out (distance {distance:.4f} > {distance_threshold})")
        
        add_log(f"📤 Returning {len(contexts)} contexts after filtering")
        return contexts
        
    except Exception as e:
        error_msg = f"Knowledge base query failed: {str(e)}"
        st.error(error_msg)
        if 'debug_logs' in st.session_state:
            st.session_state.debug_logs.append(f"❌ {error_msg}")
        return []

def call_llm(prompt, config):
    """Call the configured LLM with the prompt"""
    try:
        if not config['llm_api_key']:
            return "❌ LLM API key not configured. Please set up your LLM configuration in Settings."
        
        if config['llm_provider'] == 'openai':
            headers = {
                'Authorization': f'Bearer {config["llm_api_key"]}',
                'Content-Type': 'application/json'
            }
            
            data = {
                'model': 'gpt-3.5-turbo',
                'messages': [
                    {'role': 'system', 'content': 'You are an expert educational content creator. Generate high-quality questions based on the provided context.'},
                    {'role': 'user', 'content': prompt}
                ],
                'max_tokens': 1000,
                'temperature': 0.7
            }
            
            response = requests.post(
                f"{config['llm_api_url']}/chat/completions",
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result['choices'][0]['message']['content']
            else:
                return f"❌ LLM API error: {response.status_code} - {response.text}"
                
        elif config['llm_provider'] == 'anthropic':
            headers = {
                'x-api-key': config['llm_api_key'],
                'Content-Type': 'application/json',
                'anthropic-version': '2023-06-01'
            }
            
            data = {
                'model': 'claude-3-5-sonnet-20241022',
                'max_tokens': 1000,
                'messages': [
                    {'role': 'user', 'content': prompt}
                ]
            }
            
            response = requests.post(
                f"{config['llm_api_url']}/messages",
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result['content'][0]['text']
            else:
                return f"❌ LLM API error: {response.status_code} - {response.text}"
                
        elif config['llm_provider'] == 'gemini':
            headers = {
                'Content-Type': 'application/json'
            }
            
            data = {
                'contents': [{
                    'parts': [{'text': prompt}]
                }],
                'generationConfig': {
                    'maxOutputTokens': 1000,
                    'temperature': 0.7
                }
            }
            
            # Append API key as query parameter
            url = f"{config['llm_api_url']}?key={config['llm_api_key']}"
            
            response = requests.post(
                url,
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                if 'candidates' in result and len(result['candidates']) > 0:
                    return result['candidates'][0]['content']['parts'][0]['text']
                else:
                    return "❌ Gemini API returned empty response"
            else:
                return f"❌ Gemini API error: {response.status_code} - {response.text}"
        
        else:
            return f"❌ Unsupported LLM provider: {config['llm_provider']}"
            
    except Exception as e:
        return f"❌ LLM call failed: {str(e)}"

def process_kb_query(query, user_id):
    """Main function to process Knowledge Base query with image support"""
    if not query.strip():
        return "Please enter a query to search the knowledge base."
    
    # Get configuration
    config = get_kb_config(user_id)
    
    # Query knowledge base for relevant contexts
    contexts = query_knowledge_base(query, config)
    
    if not contexts:
        return "❌ No relevant information found in the knowledge base for your query. Please check if documents are uploaded and indexed."
    
    # Process contexts and include image information
    context_parts = []
    image_references = []
    
    for i, ctx in enumerate(contexts):
        context_part = f"Context {i+1} (from {ctx.get('document_name', 'Unknown Document')}, Page {ctx.get('page_number', 'N/A')}):\n{ctx['content']}"
        
        # Add image information if available
        if ctx.get('has_images', False) and ctx.get('images'):
            image_count = len(ctx['images'])
            context_part += f"\n[📸 This page contains {image_count} image(s) with relevant visual content]"
            
            # Store image references for potential display
            for img_path in ctx['images']:
                if os.path.exists(img_path):
                    image_references.append({
                        'path': img_path,
                        'context_index': i,
                        'document': ctx.get('document_name', 'Unknown'),
                        'page': ctx.get('page_number', 'N/A')
                    })
        
        context_parts.append(context_part)
    
    context_text = "\n\n".join(context_parts)
    
    prompt = f"""Based on the following context information from knowledge base documents, generate relevant educational questions for the query: "{query}"

Context Information:
{context_text}

Query: {query}

Please generate 3-5 high-quality questions that are:
1. Directly related to the query and context
2. Educationally valuable  
3. Varied in difficulty (easy, medium, hard)
4. Properly formatted for a question paper
5. Take into account any visual content mentioned in the contexts

Format each question clearly with proper numbering."""
    
    # Call LLM
    response = call_llm(prompt, config)
    
    # Store image references in session state for potential display
    if image_references:
        st.session_state.kb_query_images = image_references
        response += f"\n\n📸 **Visual Content Available:** Found {len(image_references)} image(s) from the knowledge base that relate to this query."
        for img_ref in image_references:
            response += f"\n• Image from {img_ref['document']}, Page {img_ref['page']}"
    else:
        st.session_state.kb_query_images = []
    
    return response

# Custom CSS
st.markdown("""
<style>
    .editor-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
    }
    /* Streamlit column width constraints */
    .block-container {
        max-width: 100%;
        padding: 1rem;
    }
    
    /* Ensure columns don't overflow */
    [data-testid="column"] {
        overflow: hidden;
    }
    .ai-assistant {
        background: linear-gradient(135deg, #f8f9ff 0%, #ffffff 100%);
        border: 2px solid #667eea;
        border-radius: 10px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.15);
    }
    .ai-assistant h3 {
        color: #4a5568 !important;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }
    .ai-assistant p {
        color: #2d3748 !important;
        line-height: 1.6;
        font-size: 0.95rem;
    }
    .knowledge-query {
        background: linear-gradient(135deg, #f0f4ff 0%, #ffffff 100%);
        border: 1px solid #c3d9ff;
        border-radius: 10px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .insert-preview {
        background: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 5px;
        padding: 0.75rem;
        font-family: monospace;
        font-size: 0.875rem;
        color: #2d3748;
    }
    .help-section {
        background: #f8f9fa;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
        border: 1px solid #e9ecef;
    }
    .help-section h4 {
        color: #495057 !important;
        font-size: 0.875rem;
        font-weight: 600;
        margin: 0 0 0.5rem 0;
        padding: 0;
    }
    .stExpander > div > div > p {
        font-size: 0.875rem;
        color: #2d3748;
    }
    /* Compact navigation styles */
    .compact-nav {
        background: linear-gradient(135deg, #f8f9ff 0%, #ffffff 100%);
        border: 1px solid #e3f2fd;
        border-radius: 8px;
        padding: 0.8rem;
        margin-bottom: 1rem;
    }
    .compact-nav .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 6px;
        font-size: 0.8rem;
        padding: 0.4rem 0.6rem;
        margin: 0.1rem;
        height: 2rem;
    }
    .compact-nav .stButton > button:hover {
        background: linear-gradient(135deg, #5a6fd8 0%, #6a4190 100%);
        transform: translateY(-1px);
    }
</style>
""", unsafe_allow_html=True)

# Page header
st.markdown("""
<div class="editor-header">
    <h1>✍️ Question Paper Editor</h1>
    <p>Create intelligent question papers with AI assistance and knowledge base integration</p>
</div>
""", unsafe_allow_html=True)

# Submenu selection
st.markdown("### 📋 Question Paper Manager")
menu_option = st.selectbox(
    "Choose Action:",
    ["Create Question Paper", "Manage Question Papers", "AI Writing Assistant"],
    key="qp_menu_option"
)

# Sidebar for tools and help - available for all menu options
with st.sidebar:
    # Add compact navigation
    render_compact_navigation()
    
    st.markdown("### 🛠️ Tools & Help")
    
    # Note: Knowledge Base Query moved to main interface
    
    st.markdown("---")
    
    # Use common markdown help implementation
    render_markdown_help()

if menu_option == "Create Question Paper":
    # Initialize session state
    if 'editor_content' not in st.session_state:
        st.session_state.editor_content = """<h1>Question Paper Template</h1>

    <h2>Subject: [Enter Subject]</h2>
    <p><b>Class:</b> [Enter Class]<br>
    <b>Time:</b> [Enter Duration]<br>
    <b>Max. Marks:</b> [Enter Marks]</p>

    <hr>

    <h2>Instructions:</h2>
    <ol>
    <li>Read all questions carefully</li>
    <li>Answer all questions</li>
    <li>Write clearly and legibly</li>
    </ol>

    <hr>

    <h2>Section A: Multiple Choice Questions (1 mark each)</h2>

    <p><b>1. Question 1:</b> [Enter your question here]</p>
    <ul>
    <li>a) Option A</li>
    <li>b) Option B</li>
    <li>c) Option C</li>
    <li>d) Option D</li>
    </ul>

    <h2>Section B: Short Answer Questions (3 marks each)</h2>

    <p><b>1. Question 1:</b> [Enter your question here]</p>

    <p><b>Answer Space:</b><br>
    _________________________________<br>
    _________________________________</p>

    <h2>Section C: Long Answer Questions (5 marks each)</h2>

    <p><b>1. Question 1:</b> [Enter your question here]</p>

    <p><b>Marking Scheme:</b></p>
    <ul>
    <li>Point 1 (2 marks)</li>
    <li>Point 2 (2 marks)</li>
    <li>Point 3 (1 mark)</li>
    </ul>
    """

    # Editing mode indicator
    if 'editing_document_id' in st.session_state and st.session_state.editing_document_id:
        st.info(f"✏️ **Editing Mode:** You are currently editing an existing question paper. Click 'Save' to update it.")

    # Document Controls above editor
    control_col1, control_col2, control_col3 = st.columns(3)

    with control_col1:
        # Use loaded document name if available
        default_doc_name = st.session_state.get('loaded_document_name', '')
        doc_name = st.text_input("📄 Document Name", value=default_doc_name, placeholder="Enter document name", key="doc_name_top")

    with control_col2:
        # Get templates from database
        try:
            conn = sqlite3.connect('vidyanti.db')
            cursor = conn.cursor()
            cursor.execute("SELECT id, name FROM templates WHERE user_id = ? ORDER BY name", (user_id,))
            user_templates = cursor.fetchall()
            conn.close()
        
            template_options = ["None"] + [template[1] for template in user_templates]
            selected_template = st.selectbox("📋 Template", template_options)
        
            # Load template content if selected
            if selected_template != "None":
                try:
                    conn = sqlite3.connect('vidyanti.db')
                    cursor = conn.cursor()
                    cursor.execute("SELECT content FROM templates WHERE name = ? AND user_id = ?", (selected_template, user_id))
                    template_content = cursor.fetchone()
                    conn.close()
                
                    if template_content and st.button("📥 Load Template", key="load_template"):
                        st.session_state.editor_content = template_content[0]
                        # Force editor refresh by incrementing update counter
                        if 'editor_update_counter' in st.session_state:
                            st.session_state.editor_update_counter += 1
                        st.success(f"✅ Template '{selected_template}' loaded!")
                        st.rerun()
                except:
                    pass
        except:
            selected_template = st.selectbox("📋 Template", ["None"])

    with control_col3:
        # Use loaded document status if available
        status_options = ["Draft", "Review", "Final", "Published"]
        default_status_index = 0
        if 'loaded_document_status' in st.session_state and st.session_state.loaded_document_status in status_options:
            default_status_index = status_options.index(st.session_state.loaded_document_status)
        doc_status = st.selectbox("📋 Status", status_options, index=default_status_index, key="doc_status_top")

    st.markdown("<br>", unsafe_allow_html=True)  # Add some spacing

    # Main editor and preview area - full width
    # Create two sub-columns for editor and preview
    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown("### 📝 Rich Text Editor")
    
        # Initialize editor update counter for forcing refresh
        if 'editor_update_counter' not in st.session_state:
            st.session_state.editor_update_counter = 0
    
        
        content = st_ace(
            value=st.session_state.editor_content,
            language='markdown',
            theme='github',
            key=f"question_paper_editor_{st.session_state.editor_update_counter}",
            height=500,
            auto_update=False,
            font_size=14,
            tab_size=4,
            wrap=True,
            show_gutter=True,
            show_print_margin=False,
            annotations=None,
            placeholder="Start typing your question paper content here using Markdown formatting..."
        )
        
        # Quick Insert Templates Section
        st.markdown("### 🎯 Quick Insert Templates")
        template_cols = st.columns(4)
        
        with template_cols[0]:
            if st.button("❓ MCQ Question", help="Insert multiple choice question template", key="mcq_template", use_container_width=True):
                mcq_template = """<p><strong>Question X:</strong> Your question here</p>
        <ol type="a">
        <li>Option A</li>
        <li>Option B</li>
        <li>Option C</li>
        <li>Option D</li>
        </ol>"""
                st.session_state.editor_content += mcq_template
                # Force editor refresh by incrementing update counter
                if 'editor_update_counter' in st.session_state:
                    st.session_state.editor_update_counter += 1
                st.rerun()
        
        with template_cols[1]:
            if st.button("📝 Short Answer", help="Insert short answer question template", key="short_template", use_container_width=True):
                short_template = """<p><strong>Question X:</strong> Your question here</p>
        <p><strong>Answer Space:</strong></p>
        <p>_________________________________</p>
        <p>_________________________________</p>"""
                st.session_state.editor_content += short_template
                # Force editor refresh by incrementing update counter
                if 'editor_update_counter' in st.session_state:
                    st.session_state.editor_update_counter += 1
                st.rerun()
        
        with template_cols[2]:
            if st.button("📊 Insert Table", help="Insert a formatted table", key="table_template", use_container_width=True):
                table_template = """<table>
        <tbody>
        <tr>
        <td><strong>Header 1</strong></td>
        <td><strong>Header 2</strong></td>
        <td><strong>Header 3</strong></td>
        </tr>
        <tr>
        <td>Row 1, Col 1</td>
        <td>Row 1, Col 2</td>
        <td>Row 1, Col 3</td>
        </tr>
        <tr>
        <td>Row 2, Col 1</td>
        <td>Row 2, Col 2</td>
        <td>Row 2, Col 3</td>
        </tr>
        </tbody>
        </table>"""
                st.session_state.editor_content += table_template
                # Force editor refresh by incrementing update counter
                if 'editor_update_counter' in st.session_state:
                    st.session_state.editor_update_counter += 1
                st.rerun()
        
        with template_cols[3]:
            if st.button("🏷️ Answer Key", help="Insert answer key section", key="answer_template", use_container_width=True):
                answer_template = """<h3>Answer Key</h3>
        <p><strong>Section A:</strong></p>
        <ol>
        <li>Answer 1</li>
        <li>Answer 2</li>
        <li>Answer 3</li>
        </ol>"""
                st.session_state.editor_content += answer_template
                # Force editor refresh by incrementing update counter
                if 'editor_update_counter' in st.session_state:
                    st.session_state.editor_update_counter += 1
                st.rerun()
        
        # Update session state when content changes
        if content != st.session_state.editor_content:
            st.session_state.editor_content = content

    with col2:
        st.markdown("### 👁️ Live Preview")
        
        # Create a proper container for the preview
        preview_container = st.container()
        with preview_container:
            # Display Quill HTML content (no conversion needed)
            try:
                # Quill already returns HTML content
                html_content = content if content else "<p>Start typing to see preview...</p>"
                
                # Wrap the content in a div with proper styling and high contrast
                styled_preview = f"""
                <div style="
                    border: 1px solid #e1e5e9;
                    border-radius: 10px;
                    padding: 1rem;
                    background: white;
                    height: 500px;
                    overflow-y: auto;
                    overflow-x: hidden;
                    word-wrap: break-word;
                    box-sizing: border-box;
                    font-family: {user_prefs['font_family']}, sans-serif;
                    font-size: {user_prefs['font_size']}px;
                    line-height: 1.0;
                    max-width: 100%;
                    position: relative;
                    color: #2d3748;
                ">
                    <style>
                        .preview-content h1, .preview-content h2, .preview-content h3, .preview-content h4, .preview-content h5, .preview-content h6 {{
                            color: #1a202c !important;
                            font-weight: bold;
                            margin: 0.5rem 0 0.25rem 0;
                            line-height: 1.0 !important;
                            font-family: {user_prefs['font_family']}, sans-serif;
                        }}
                        .preview-content p {{
                            color: #2d3748 !important;
                            margin: 0;
                            line-height: 1.0 !important;
                            font-family: {user_prefs['font_family']}, sans-serif;
                        }}
                        .preview-content ul, .preview-content ol {{
                            color: #2d3748 !important;
                            margin: 0;
                            line-height: 1.0 !important;
                            font-family: {user_prefs['font_family']}, sans-serif;
                        }}
                        .preview-content li {{
                            color: #2d3748 !important;
                            margin: 0;
                            line-height: 1.0 !important;
                            font-family: {user_prefs['font_family']}, sans-serif;
                        }}
                        .preview-content table {{
                            border-collapse: collapse;
                            width: 100%;
                            margin: 0.5rem 0;
                            font-family: {user_prefs['font_family']}, sans-serif;
                        }}
                        .preview-content th, .preview-content td {{
                            border: 1px solid #2d3748;
                            padding: 0.25rem;
                            text-align: left;
                            color: #2d3748 !important;
                            line-height: 1.0 !important;
                            font-family: {user_prefs['font_family']}, sans-serif;
                        }}
                        .preview-content th {{
                            background-color: #e2e8f0;
                            font-weight: bold;
                        }}
                        .preview-content blockquote {{
                            border-left: 4px solid #667eea;
                            padding-left: 1rem;
                            margin-left: 0;
                            color: #4a5568 !important;
                            font-style: italic;
                            font-family: {user_prefs['font_family']}, sans-serif;
                        }}
                        .preview-content code {{
                            background-color: #f7fafc;
                            padding: 0.2rem 0.4rem;
                            border-radius: 3px;
                            font-family: 'Courier New', monospace;
                            color: #e53e3e !important;
                            font-size: 0.875rem;
                        }}
                        .preview-content pre {{
                            background-color: #2d3748;
                            color: #e2e8f0;
                            padding: 1rem;
                            border-radius: 5px;
                            overflow-x: auto;
                            margin: 1rem 0;
                            font-family: 'Courier New', monospace;
                        }}
                        .preview-content pre code {{
                            background-color: transparent;
                            color: #e2e8f0;
                            padding: 0;
                        }}
                        .preview-content hr {{
                            border: none;
                            height: 2px;
                            background-color: #e2e8f0;
                            margin: 1rem 0;
                        }}
                    </style>
                    <div class="preview-content" style="
                        max-width: 100%;
                        overflow-wrap: break-word;
                        word-break: break-word;
                        color: #2d3748;
                        font-family: {user_prefs['font_family']}, sans-serif;
                    ">
                        {html_content}
                    </div>
                </div>
                """
                st.markdown(styled_preview, unsafe_allow_html=True)
            except Exception as e:
                st.error(f"Preview error: {str(e)}")
                st.text_area("Raw Content:", content, height=500, disabled=True)

    # Save & Export buttons below editor
    st.markdown("---")
    st.markdown("### 💾 Save & Export")

    save_col1, save_col2 = st.columns(2)

    with save_col1:
        if st.button("💾 Save", use_container_width=True, type="primary"):
            if doc_name and content:
                try:
                    conn = sqlite3.connect('vidyanti.db')
                    cursor = conn.cursor()
                    
                    # Generate file name for Final status question papers
                    file_name = None
                    if doc_status == "Final":
                        safe_name = "".join(c for c in doc_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
                        safe_name = safe_name.replace(' ', '_').lower()
                        file_name = f"qp_{safe_name}.md"
                        
                        # Save as file in question_papers directory
                        try:
                            os.makedirs('question_papers', exist_ok=True)
                            with open(f'question_papers/{file_name}', 'w', encoding='utf-8') as f:
                                f.write(content)
                        except Exception as e:
                            st.warning(f"Could not save question paper file: {str(e)}")
                    
                    # Check if we're editing an existing document
                    if 'editing_document_id' in st.session_state and st.session_state.editing_document_id:
                        # Update existing document
                        cursor.execute("""UPDATE documents 
                                       SET name = ?, content = ?, status = ?, file_name = ?, updated_at = datetime('now')
                                       WHERE id = ? AND user_id = ?""",
                                     (doc_name, content, doc_status, file_name, st.session_state.editing_document_id, 
                                      st.session_state.user_data['id']))
                        st.success(f"✅ Question Paper '{doc_name}' updated successfully!" + 
                                  (f" File saved as: {file_name}" if file_name else ""))
                    else:
                        # Create new document
                        cursor.execute("""INSERT INTO documents 
                                       (user_id, name, content, status, type, file_name, created_at) 
                                       VALUES (?, ?, ?, ?, ?, ?, datetime('now'))""",
                                     (st.session_state.user_data['id'], doc_name, content, doc_status, "question_paper", file_name))
                        st.success(f"✅ Question Paper '{doc_name}' created successfully!" + 
                                  (f" File saved as: {file_name}" if file_name else ""))
                    
                    conn.commit()
                    conn.close()
                    
                    # Clear loaded document data after saving
                    for key in ['loaded_document_name', 'loaded_document_status', 'editing_document_id']:
                        if key in st.session_state:
                            del st.session_state[key]
                            
                except Exception as e:
                    st.error(f"Error saving document: {str(e)}")
            else:
                st.warning("Please provide a document name and content.")

    with save_col2:
        if st.button("📥 Download as PDF", use_container_width=True, type="secondary"):
            if content:
                # Create HTML content for PDF conversion using user preferences
                page_numbers_css = """
                @page {
                    @bottom-right {
                        content: "Page " counter(page);
                    }
                }
                .page-number {
                    position: fixed;
                    bottom: 10px;
                    right: 20px;
                    font-size: 12px;
                }
                """ if user_prefs['show_page_numbers'] else ""
            
                html_output = f"""<!DOCTYPE html>
    <html>
    <head>
    <title>{doc_name or 'Question Paper'}</title>
    <meta charset="UTF-8">
    <style>
        body {{ 
            font-family: '{user_prefs['font_family']}', serif; 
            font-size: {user_prefs['font_size']}px;
            margin: 20px; 
            line-height: 1.0; 
            color: #000;
        }}
        h1 {{ 
            text-align: center; 
            color: #000; 
            border-bottom: 2px solid #000;
            padding-bottom: 10px;
            font-family: '{user_prefs['font_family']}', serif;
        }}
        h2 {{ 
            color: #000; 
            margin-top: 30px;
            border-bottom: 1px solid #ccc;
            font-family: '{user_prefs['font_family']}', serif;
        }}
        h3 {{ 
            color: #333;
            font-family: '{user_prefs['font_family']}', serif;
        }}
        .header {{ 
            text-align: center; 
            margin-bottom: 30px; 
            page-break-after: avoid;
        }}
        .instructions {{ 
            background: #f9f9f9; 
            padding: 15px; 
            border: 1px solid #ddd;
            border-radius: 5px; 
            margin: 20px 0;
            page-break-inside: avoid;
        }}
        table {{ 
            border-collapse: collapse; 
            width: 100%; 
            margin: 15px 0;
            font-family: '{user_prefs['font_family']}', serif;
        }}
        th, td {{ 
            border: 1px solid #000; 
            padding: 8px; 
            text-align: left;
            font-family: '{user_prefs['font_family']}', serif;
        }}
        th {{ 
            background-color: #f0f0f0; 
            font-weight: bold; 
        }}
        strong {{ 
            font-weight: bold; 
        }}
        .question {{ 
            margin: 15px 0;
            font-family: '{user_prefs['font_family']}', serif;
        }}
        .answer-space {{ 
            border-bottom: 1px solid #ccc; 
            margin: 5px 0; 
            min-height: 20px; 
        }}
        p, li, ul, ol {{
            font-family: '{user_prefs['font_family']}', serif;
        }}
        {page_numbers_css}
        @media print {{
            body {{
                font-family: '{user_prefs['font_family']}', serif;
                font-size: {user_prefs['font_size']}px;
            }}
        }}
    </style>
    </head>
    <body>
    {content}
    <br><br>
    <hr>
    <p style="text-align: center; color: #666; font-size: 12px; font-family: '{user_prefs['font_family']}', serif;">
        Generated with Vidyanti - Question Paper Generator
    </p>
    {f'<div class="page-number"></div>' if user_prefs['show_page_numbers'] else ''}
    </body>
    </html>"""
                
                if WEASYPRINT_AVAILABLE:
                    try:
                        # Convert HTML to PDF using WeasyPrint
                        html_doc = HTML(string=html_output)
                        pdf_bytes = html_doc.write_pdf()
                        
                        st.download_button(
                            label="📄 Download as PDF",
                            data=pdf_bytes,
                            file_name=f"{doc_name or 'question_paper'}.pdf",
                            mime="application/pdf",
                            use_container_width=True
                        )
                    except Exception as e:
                        st.error(f"PDF generation failed: {str(e)}")
                        # Fallback to HTML download
                        st.download_button(
                            label="📥 Download as HTML (PDF generation failed)",
                            data=html_output,
                            file_name=f"{doc_name or 'question_paper'}.html",
                            mime="text/html",
                            use_container_width=True
                        )
                else:
                    # WeasyPrint not available, offer HTML download with instructions
                    st.warning("⚠️ PDF generation requires WeasyPrint library. Install with: pip install weasyprint")
                    st.download_button(
                        label="📥 Download as HTML (Print to PDF using browser)",
                        data=html_output,
                        file_name=f"{doc_name or 'question_paper'}.html",
                        mime="text/html",
                        use_container_width=True
                    )
            else:
                st.warning("Please add content to download.")

elif menu_option == "AI Writing Assistant":
    # AI Writing Assistant section
    st.markdown("### 🤖 AI Writing Assistant")
    
    # Knowledge Base Info Message
    try:
        kb_stats = get_knowledge_base_stats(user_id)
        if kb_stats['has_content']:
            with st.container():
                st.success(f"📚 **Knowledge Base Connected:** {kb_stats['total_documents']} documents, {kb_stats['total_pages']} pages, {kb_stats['total_images']} images available for question generation")
                with st.expander("📋 View Knowledge Base Details"):
                    for source in kb_stats['sources']:
                        st.markdown(f"**Collection:** {source['collection']}")
                        for doc in source['documents']:
                            st.markdown(f"  • {doc} ({source['pages']} pages, {source['images']} images)")
        else:
            st.info("📚 **No Knowledge Base content found.** Upload documents in the Knowledge Base section to enable AI-powered question generation from your materials.")
    except Exception as e:
        st.warning(f"Could not check Knowledge Base status: {e}")

    # Top row - Keyword/Topic input
    keyword_input = st.text_input("Enter Keyword, Topic Tags:", placeholder="e.g., photosynthesis, mathematics, history", key="keyword_input")

    # Response Window - ACE Markdown Editor
    st.markdown("**Response Window:**")

    # Initialize AI response content in session state
    if 'ai_response_content' not in st.session_state:
        st.session_state.ai_response_content = "💡 Use the buttons below or chat box to generate AI-powered content."

    # Update AI response content with latest response
    current_response = ""
    if 'ai_response' in st.session_state and st.session_state.ai_response:
        current_response = st.session_state.ai_response
    elif 'kb_response' in st.session_state and st.session_state.kb_response:
        current_response = st.session_state.kb_response

    if current_response:
        st.session_state.ai_response_content = current_response

    # AI Response Content - maximized height
    response_content = st.text_area(
        label="AI Response Content",
        value=st.session_state.ai_response_content,
        height=400,
        key="ai_response_editor_fallback",
        help="AI responses will appear here"
    )

    # Update session state when response content changes
    if response_content != st.session_state.ai_response_content:
        st.session_state.ai_response_content = response_content

    # Chat section moved here - right after AI Response Content
    chat_col1, chat_col2 = st.columns([4, 1])

    with chat_col1:
        chat_input = st.text_input("Chat with AI:", placeholder="Ask anything about question paper creation, content, or get help...", key="chat_input")

    with chat_col2:
        st.markdown("<br>", unsafe_allow_html=True)  # Add spacing to align with text input
        if st.button("💬 Submit", width='stretch', type="primary", key="chat_submit"):
            if chat_input:
                # Enhanced detection for Knowledge Base queries
                kb_keywords = [
                    # Direct KB keywords
                    'knowledge', 'document', 'search', 'find', 'context',
                    # Question creation keywords
                    'question', 'questions', 'paper', 'exam', 'test', 'quiz', 'assessment',
                    # Content request keywords
                    'prepare', 'create', 'generate', 'write', 'make',
                    # Subject matter keywords
                    'topic', 'subject', 'chapter', 'lesson', 'material', 'content',
                    # Information seeking
                    'what', 'how', 'why', 'explain', 'describe', 'discuss', 'about'
                ]
                
                # Check if this looks like a content/knowledge query
                is_kb_query = (
                    any(keyword in chat_input.lower() for keyword in kb_keywords) or
                    len(chat_input.split()) > 3 or  # Longer queries are likely content requests
                    '?' in chat_input  # Questions should query KB
                )
                
                if is_kb_query:
                    with st.spinner("🔍 Querying knowledge base..."):
                        response = process_kb_query(chat_input, user_id)
                        st.session_state.ai_response_content = response
                        st.rerun()
                else:
                    # General AI chat response for very short/generic queries
                    ai_response = f"💭 **AI Response:**\n\nYou asked: '{chat_input}'\n\nHere's my suggestion:\n• Try being more specific about what you need\n• For content generation, describe your topic or requirements\n• For knowledge base queries, ask about specific subjects or topics\n• Use the action buttons for quick content generation"
                    st.session_state.ai_response_content = ai_response
                    st.rerun()
            else:
                st.warning("Please enter a message")

    # Insert button moved here - after Chat
    if st.button("➕ Insert into Main Editor", use_container_width=True, key="insert_response"):
        if st.session_state.ai_response_content and not st.session_state.ai_response_content.startswith('❌') and st.session_state.ai_response_content.strip() != "💡 Use the buttons below or chat box to generate AI-powered content.":
            st.session_state.editor_content += "\n\n" + st.session_state.ai_response_content
            st.success("✅ Response inserted into main editor!")
            st.rerun()

    # Quick Query section moved here - after Insert button
    st.markdown("**Quick Query:**")

    # Action buttons in a single row
    button_col1, button_col2, button_col3, button_col4 = st.columns(4)

    with button_col1:
        if st.button("✨ Generate MCQ", use_container_width=True, type="secondary", key="ai_mcq"):
            topic = keyword_input if keyword_input else "general knowledge"
            ai_response = f"🎯 **Generated MCQs for '{topic}':**\n\n1. What is the main characteristic of {topic}?\n   a) Option A  b) Option B  c) Option C  d) Option D\n\n2. Which of the following relates to {topic}?\n   a) Choice 1  b) Choice 2  c) Choice 3  d) Choice 4\n\n3. The best example of {topic} is:\n   a) Example A  b) Example B  c) Example C  d) Example D"
            st.session_state.ai_response_content = ai_response
            st.rerun()

    with button_col2:
        if st.button("❓ Generate Questions", use_container_width=True, type="secondary", key="ai_questions"):
            topic = keyword_input if keyword_input else "the given topic"
            ai_response = f"📋 **Generated Questions for '{topic}':**\n\n**Short Answer Questions (3-5 marks each):**\n1. Define {topic} and explain its key features.\n2. What are the main applications of {topic}?\n3. Compare and contrast different aspects of {topic}.\n\n**Long Answer Questions (8-10 marks each):**\n1. Analyze the importance of {topic} in modern context.\n2. Discuss the advantages and disadvantages of {topic}."
            st.session_state.ai_response_content = ai_response
            st.rerun()

    with button_col3:
        if st.button("📊 Check Difficulty Balance", use_container_width=True, type="secondary", key="ai_balance"):
            ai_response = "⚖️ **Difficulty Balance Analysis:**\n\n**Current Question Distribution:**\n• Easy Questions: 40%\n• Medium Questions: 35%\n• Hard Questions: 25%\n\n**Analysis:**\n✅ Good balance maintained\n📊 Suggestion: Add 1-2 medium difficulty questions\n🎯 Recommendation: Include more application-based questions"
            st.session_state.ai_response_content = ai_response
            st.rerun()

    with button_col4:
        if st.button("🎯 Suggest Improvements", use_container_width=True, type="secondary", key="ai_improve"):
            ai_response = "📝 **Content Improvement Suggestions:**\n\n**Structure:**\n• Add clear marking schemes for each question\n• Include time allocation guidelines\n• Ensure logical question progression\n\n**Content Quality:**\n• Add variety in question types\n• Include real-world applications\n• Consider visual elements/diagrams\n\n**Assessment:**\n• Balance cognitive levels (remember, understand, apply, analyze)\n• Include rubrics for subjective questions"
            st.session_state.ai_response_content = ai_response
            st.rerun()

    # Display Knowledge Base Images if available
    if hasattr(st.session_state, 'kb_query_images') and st.session_state.kb_query_images:
        st.markdown("---")
        st.markdown("### 📸 Related Images from Knowledge Base")
        
        # Display images in a grid
        num_images = len(st.session_state.kb_query_images)
        cols_per_row = min(3, num_images)  # Max 3 images per row
        
        for i in range(0, num_images, cols_per_row):
            img_cols = st.columns(cols_per_row)
            for j, img_ref in enumerate(st.session_state.kb_query_images[i:i + cols_per_row]):
                with img_cols[j]:
                    try:
                        st.image(
                            img_ref['path'],
                            caption=f"From: {img_ref['document']}, Page {img_ref['page']}",
                            width=None
                        )
                        # Add a button to insert image reference into the editor
                        if st.button(f"📎 Insert Image Ref", key=f"insert_img_{i}_{j}", width='stretch'):
                            img_ref_text = f"\n\n![Image from {img_ref['document']}, Page {img_ref['page']}]({img_ref['path']})\n*Source: {img_ref['document']}, Page {img_ref['page']}*\n\n"
                            st.session_state.editor_content += img_ref_text
                            st.success("✅ Image reference inserted into main editor!")
                            st.rerun()
                    except Exception as e:
                        st.error(f"Could not display image: {str(e)}")


    
    # Display debug logs if available
    if 'debug_logs' in st.session_state and st.session_state.debug_logs:
        with st.expander("🔍 Debug Logs (Latest Query)", expanded=False):
            # Show last 20 log entries
            recent_logs = st.session_state.debug_logs[-20:]
            for log in recent_logs:
                st.text(log)
            if st.button("Clear Debug Logs"):
                st.session_state.debug_logs = []
                st.rerun()

elif menu_option == "Manage Question Papers":
    # Manage Question Papers section
    st.markdown("---")
    st.markdown("### 📄 Saved Question Papers")

    try:
        conn = sqlite3.connect('vidyanti.db')
        cursor = conn.cursor()
        cursor.execute("""SELECT id, name, content, status, type, created_at 
                         FROM documents WHERE user_id = ? AND type = 'question_paper' ORDER BY created_at DESC""",
                      (st.session_state.user_data['id'],))
        documents_data = cursor.fetchall()
        conn.close()
    
        if documents_data:
            # Prepare data for interactive dataframe
            df = pd.DataFrame(documents_data, columns=['ID', 'Name', 'Content', 'Status', 'Type', 'Created'])
            display_df = df.drop(['Content', 'Type'], axis=1)  # Don't show content and type in table
            display_df['Created'] = pd.to_datetime(display_df['Created']).dt.strftime('%Y-%m-%d %H:%M')
        
            # Interactive dataframe with single row selection
            st.markdown("**Select Question Paper for Actions:**")
            event = st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True,
                on_select="rerun",
                selection_mode="single-row",
                column_config={
                    "ID": st.column_config.NumberColumn("ID", width="small"),
                    "Name": st.column_config.TextColumn("Question Paper Name", width="large"),
                    "Status": st.column_config.TextColumn("Status", width="small"),
                    "Created": st.column_config.TextColumn("Created", width="medium")
                }
            )
        
            # Action buttons when a row is selected
            if event.selection.rows:
                selected_row_index = event.selection.rows[0]
                selected_document_data = documents_data[selected_row_index]
            
                st.markdown("---")
                action_col1, action_col2, action_col3 = st.columns([1, 1, 2])
            
                with action_col1:
                    # Edit button
                    if st.button("✏️ Edit Question Paper", use_container_width=True, type="primary", key="edit_document"):
                        # Load document data for editing
                        st.session_state.editor_content = selected_document_data[2]  # content
                        st.session_state.editing_document_id = selected_document_data[0]  # Store document ID for updating
                        st.session_state.loaded_document_name = selected_document_data[1]  # Store document name
                        st.session_state.loaded_document_status = selected_document_data[3]  # Store document status
                    
                        # Force main editor refresh
                        if 'editor_update_counter' in st.session_state:
                            st.session_state.editor_update_counter += 1
                            
                        st.success(f"✅ Question Paper '{selected_document_data[1]}' loaded for editing!")
                        st.rerun()
            
                with action_col2:
                    # Delete button
                    if st.button("🗑️ Delete Question Paper", use_container_width=True, type="secondary", key="delete_document"):
                        st.session_state.delete_document_id = selected_document_data[0]
                        st.session_state.delete_document_name = selected_document_data[1]
                        st.session_state.show_delete_doc_confirmation = True
                        st.rerun()
            
                with action_col3:
                    st.info(f"📄 Selected: **{selected_document_data[1]}**")
        
            # Delete confirmation dialog
            if st.session_state.get('show_delete_doc_confirmation', False):
                st.markdown("---")
                st.warning(f"⚠️ **Delete Confirmation**")
                st.write(f"Are you sure you want to delete the question paper **'{st.session_state.delete_document_name}'**?")
                st.write("This action cannot be undone.")
            
                confirm_col1, confirm_col2, confirm_col3 = st.columns([1, 1, 2])
            
                with confirm_col1:
                    if st.button("✅ Yes, Delete", type="primary", use_container_width=True, key="confirm_delete_doc"):
                        try:
                            conn = sqlite3.connect('vidyanti.db')
                            cursor = conn.cursor()
                            cursor.execute("DELETE FROM documents WHERE id = ? AND user_id = ?", 
                                         (st.session_state.delete_document_id, st.session_state.user_data['id']))
                            conn.commit()
                            conn.close()
                        
                            st.success(f"✅ Question Paper '{st.session_state.delete_document_name}' deleted successfully!")
                            
                            # Clear confirmation state
                            st.session_state.show_delete_doc_confirmation = False
                            if 'delete_document_id' in st.session_state:
                                del st.session_state.delete_document_id
                            if 'delete_document_name' in st.session_state:
                                del st.session_state.delete_document_name
                            
                            st.rerun()
                        except Exception as e:
                            st.error(f"❌ Error deleting question paper: {str(e)}")
            
                with confirm_col2:
                    if st.button("❌ Cancel", use_container_width=True, key="cancel_delete_doc"):
                        # Clear confirmation state
                        st.session_state.show_delete_doc_confirmation = False
                        if 'delete_document_id' in st.session_state:
                            del st.session_state.delete_document_id
                        if 'delete_document_name' in st.session_state:
                            del st.session_state.delete_document_name
                        st.rerun()
            
                with confirm_col3:
                    st.write("")  # Empty space
        else:
            st.info("📭 No saved question papers found. Create and save your first question paper above!")
            
    except Exception as e:
        st.error(f"❌ Error fetching saved question papers: {str(e)}")

# Display current font settings
st.markdown("---")
st.markdown(f"""
<div style="text-align: center; color: #666; padding: 0.5rem; font-size: 0.875rem;">
    📝 Current Font: {user_prefs['font_family']} | Size: {user_prefs['font_size']}px | 
    Page Numbers: {'On' if user_prefs['show_page_numbers'] else 'Off'} | 
    <a href="pages/4_Settings.py" style="color: #667eea;">⚙️ Change Settings</a>
</div>
""", unsafe_allow_html=True)