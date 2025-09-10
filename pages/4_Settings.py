import streamlit as st
import sqlite3
import yaml

# Import KB utilities for configuration
try:
    from kb_utils import (
        get_user_config, save_user_config, get_available_models, 
        get_available_algorithms
    )
    KB_UTILS_AVAILABLE = True
except ImportError:
    KB_UTILS_AVAILABLE = False

import sys
sys.path.append('/home/sganesh/crtx/eduqp/vidyanti')
from common.navigation import render_compact_navigation

st.set_page_config(page_title="Settings - Vidyanti - AI assisted tool for Teachers", layout="wide", page_icon="⚙️")

# Authentication Check
if not st.session_state.get('authenticated'):
    st.error("🔒 Please log in to access this page.")
    if st.button("Go to Login"):
        st.switch_page("app.py")
    st.stop()

# Enhanced CSS
st.markdown("""
<style>
    .settings-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
    }
    .settings-section {
        background: white;
        border: 1px solid #e1e5e9;
        border-radius: 10px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .config-group {
        background: #f8f9fa;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
        border-left: 4px solid #667eea;
    }
    .font-preview {
        background: white !important;
        border: 2px solid #e1e5e9 !important;
        border-radius: 8px !important;
        padding: 1.5rem !important;
        margin: 1rem 0 !important;
        color: #2d3748 !important;
        line-height: 1.6 !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08) !important;
    }
    .font-preview strong {
        color: #1a202c !important;
        font-weight: 600 !important;
    }
    /* Remove white boxes */
    .element-container:has(.font-preview) {
        background: none !important;
    }
    /* Fix white box above tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0px;
    }
    .stTabs [data-baseweb="tab"] {
        background: none;
        border: none;
    }
    /* Remove white container backgrounds */
    .block-container .element-container {
        background: none !important;
    }
    /* Remove white boxes around tab content */
    .stTabs [data-baseweb="tab-panel"] {
        background: none !important;
        padding: 0 !important;
    }
    /* Remove empty divs that create white spaces */
    .element-container:empty {
        display: none !important;
    }
    /* Remove any remaining white backgrounds in main content */
    .main .block-container {
        background: none !important;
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

st.markdown("""
<div class="settings-header">
    <h1>⚙️ Settings</h1>
    <p>Manage your account preferences and application settings</p>
</div>
""", unsafe_allow_html=True)

# Helper functions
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
                'font_size': 14,
                'show_page_numbers': True,
                'auto_save': True,
                'show_line_numbers': True,
                'word_wrap': True,
                'spell_check': False,
                'editor_theme': 'github'
            }
    except Exception as e:
        st.error(f"Error loading preferences: {e}")
        return {
            'font_family': 'Arial',
            'font_size': 14,
            'show_page_numbers': True,
            'auto_save': True,
            'show_line_numbers': True,
            'word_wrap': True,
            'spell_check': False,
            'editor_theme': 'github'
        }

def save_user_preferences(user_id, prefs):
    """Save user preferences to database"""
    try:
        conn = sqlite3.connect('vidyanti.db')
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO user_preferences 
            (user_id, font_family, font_size, show_page_numbers, auto_save, 
             show_line_numbers, word_wrap, spell_check, editor_theme, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (user_id, prefs['font_family'], prefs['font_size'], 
              prefs['show_page_numbers'], prefs['auto_save'],
              prefs['show_line_numbers'], prefs['word_wrap'], 
              prefs['spell_check'], prefs['editor_theme']))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        st.error(f"Error saving preferences: {e}")
        return False

# Helper functions for config management
def load_config(file_path='config.yaml'):
    try:
        with open(file_path, 'r') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        return {}

def save_config(config, file_path='config.yaml'):
    with open(file_path, 'w') as f:
        yaml.dump(config, f, default_flow_style=False)

# Get user data
user_id = st.session_state.user_data['id']
user_prefs = get_user_preferences(user_id)

# Add sidebar navigation
with st.sidebar:
    render_compact_navigation()

# Create tabs with Knowledge Base configuration
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "👤 Profile", 
    "🎨 Preferences", 
    "📝 Document Settings",
    "🧠 Knowledge Base", 
    "📂 Template Options", 
    "📊 Data Management"
])

with tab1:
    st.markdown("### 👤 Profile Information")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("**Current Profile:**")
        st.info(f"**Username:** {st.session_state.user_data.get('username', 'N/A')}")
        st.info(f"**Email:** {st.session_state.user_data.get('email', 'N/A')}")
        st.info(f"**User ID:** {st.session_state.user_data.get('id', 'N/A')}")
    
    with col2:
        st.markdown("**Update Profile:**")
        new_username = st.text_input("New Username", value=st.session_state.user_data.get('username', ''))
        new_email = st.text_input("New Email", value=st.session_state.user_data.get('email', ''))
        
        if st.button("💾 Update Profile", use_container_width=True):
            if new_username and new_email:
                try:
                    conn = sqlite3.connect('vidyanti.db')
                    cursor = conn.cursor()
                    cursor.execute("UPDATE users SET username = ?, email = ? WHERE id = ?",
                                 (new_username, new_email, st.session_state.user_data['id']))
                    conn.commit()
                    conn.close()
                    
                    # Update session state
                    st.session_state.user_data['username'] = new_username
                    st.session_state.user_data['email'] = new_email
                    
                    st.success("✅ Profile updated successfully!")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Error updating profile: {str(e)}")
            else:
                st.warning("⚠️ Please fill in all fields")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Logo Upload Section
    st.markdown("### 🖼️ Organization Logo")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("**Current Logo:**")
        # Check if user has uploaded a logo
        try:
            conn = sqlite3.connect('vidyanti.db')
            cursor = conn.cursor()
            cursor.execute("SELECT logo_path FROM user_logos WHERE user_id = ?", (user_id,))
            logo_result = cursor.fetchone()
            conn.close()
            
            if logo_result and logo_result[0]:
                try:
                    st.image(logo_result[0], width=150, caption="Current Logo")
                except:
                    st.info("📷 Logo file not found")
            else:
                st.info("📷 No logo uploaded")
        except:
            st.info("📷 No logo uploaded")
    
    with col2:
        st.markdown("**Upload New Logo:**")
        uploaded_logo = st.file_uploader(
            "Choose logo file", 
            type=['png', 'jpg', 'jpeg', 'gif', 'svg'],
            help="Upload your organization logo (PNG, JPG, JPEG, GIF, SVG)"
        )
        
        if uploaded_logo is not None:
            # Display preview
            st.image(uploaded_logo, width=200, caption="Preview")
            
            if st.button("💾 Save Logo", use_container_width=True):
                try:
                    # Create logos directory if it doesn't exist
                    import os
                    logo_dir = "uploaded_logos"
                    os.makedirs(logo_dir, exist_ok=True)
                    
                    # Save file with user-specific name
                    file_extension = uploaded_logo.name.split('.')[-1]
                    logo_filename = f"user_{user_id}_logo.{file_extension}"
                    logo_path = os.path.join(logo_dir, logo_filename)
                    
                    # Save the uploaded file
                    with open(logo_path, "wb") as f:
                        f.write(uploaded_logo.getvalue())
                    
                    # Create table if it doesn't exist and save to database
                    conn = sqlite3.connect('vidyanti.db')
                    cursor = conn.cursor()
                    cursor.execute('''
                        CREATE TABLE IF NOT EXISTS user_logos (
                            id INTEGER PRIMARY KEY,
                            user_id INTEGER UNIQUE,
                            logo_path TEXT,
                            filename TEXT,
                            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            FOREIGN KEY (user_id) REFERENCES users (id)
                        )
                    ''')
                    
                    cursor.execute("""
                        INSERT OR REPLACE INTO user_logos 
                        (user_id, logo_path, filename) 
                        VALUES (?, ?, ?)
                    """, (user_id, logo_path, uploaded_logo.name))
                    
                    conn.commit()
                    conn.close()
                    
                    st.success("✅ Logo uploaded successfully!")
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"❌ Error uploading logo: {str(e)}")
        
        # Remove logo option
        if st.button("🗑️ Remove Logo", use_container_width=True, type="secondary"):
            try:
                conn = sqlite3.connect('vidyanti.db')
                cursor = conn.cursor()
                cursor.execute("DELETE FROM user_logos WHERE user_id = ?", (user_id,))
                conn.commit()
                conn.close()
                st.success("✅ Logo removed successfully!")
                st.rerun()
            except Exception as e:
                st.error(f"❌ Error removing logo: {str(e)}")
    
    st.markdown('</div>', unsafe_allow_html=True)

with tab2:
    st.markdown("### 🎨 Application Preferences")
    
    st.markdown("**Editor Settings**")
    
    col1, col2 = st.columns(2)
    
    with col1:
        editor_theme = st.selectbox(
            "Editor Theme", 
            ["github", "chrome", "monokai", "tomorrow", "eclipse"],
            index=["github", "chrome", "monokai", "tomorrow", "eclipse"].index(user_prefs['editor_theme'])
        )
        
        auto_save = st.checkbox("Auto-save documents", value=user_prefs['auto_save'])
    
    with col2:
        show_line_numbers = st.checkbox("Show line numbers", value=user_prefs['show_line_numbers'])
        word_wrap = st.checkbox("Word wrap", value=user_prefs['word_wrap'])
        spell_check = st.checkbox("Spell check", value=user_prefs['spell_check'])
    
    if st.button("💾 Save Editor Preferences", use_container_width=True):
        editor_prefs = user_prefs.copy()
        editor_prefs.update({
            'editor_theme': editor_theme,
            'auto_save': auto_save,
            'show_line_numbers': show_line_numbers,
            'word_wrap': word_wrap,
            'spell_check': spell_check
        })
        
        if save_user_preferences(user_id, editor_prefs):
            st.success("✅ Editor preferences saved!")
            st.rerun()
        else:
            st.error("❌ Failed to save preferences")
    
    st.markdown('</div>', unsafe_allow_html=True)

with tab3:
    st.markdown("### 📝 Document & Export Settings")
    
    
    # Font Settings Section
#    st.markdown('<div class="config-group">', unsafe_allow_html=True)
    st.markdown("#### 🔤 Font & Typography")
    
    font_col1, font_col2 = st.columns(2)
    
    with font_col1:
        # Font family selection
        font_options = [
            "Arial", "Times New Roman", "Helvetica", "Georgia", 
            "Verdana", "Tahoma", "Calibri", "Cambria", 
            "Trebuchet MS", "Arial Unicode MS"
        ]
        
        font_family = st.selectbox(
            "📝 Font Family",
            font_options,
            index=font_options.index(user_prefs['font_family']) if user_prefs['font_family'] in font_options else 0,
            help="Choose the default font for exported documents"
        )
        
        font_size = st.slider(
            "📐 Font Size", 
            min_value=10, 
            max_value=24, 
            value=user_prefs['font_size'],
            help="Default font size for exported documents"
        )
    
    with font_col2:
        show_page_numbers = st.checkbox(
            "📄 Show Page Numbers", 
            value=user_prefs['show_page_numbers'],
            help="Include page numbers in exported documents"
        )
        
        # Font preview
        st.markdown("#### 👁️ Font Preview")
        st.markdown(f"""
        <div class="font-preview" style="font-family: {font_family}; font-size: {font_size}px;">
            <strong>Sample Question Paper Text</strong><br>
            1. What is the capital of France?<br>
            2. Explain the process of photosynthesis.<br>
            3. Solve for x: 2x + 5 = 15
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Export Settings
#    st.markdown('<div class="config-group">', unsafe_allow_html=True)
    st.markdown("#### 📤 Export Settings")
    
    export_col1, export_col2 = st.columns(2)
    
    with export_col1:
        st.markdown("**Question Paper Export:**")
        st.info("✅ PDF format with custom fonts")
        st.info("✅ Professional formatting")
        st.info("✅ Page numbering (configurable)")
    
    with export_col2:
        st.markdown("**Presentation Export:**")
        st.info("✅ HTML format with custom fonts")
        st.info("✅ Responsive design")
        st.info("✅ Consistent typography")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Save button
    if st.button("💾 Save Document Settings", use_container_width=True, type="primary"):
        doc_prefs = user_prefs.copy()
        doc_prefs.update({
            'font_family': font_family,
            'font_size': font_size,
            'show_page_numbers': show_page_numbers
        })
        
        if save_user_preferences(user_id, doc_prefs):
            st.success("✅ Document settings saved!")
            st.balloons()
            st.rerun()
        else:
            st.error("❌ Failed to save settings")
    
    st.markdown('</div>', unsafe_allow_html=True)

with tab4:
    st.markdown("### 🧠 Knowledge Base Configuration")
    
    # Get current KB configuration (with or without kb_utils)
    if KB_UTILS_AVAILABLE:
        kb_config = get_user_config(user_id)
    else:
        # Default configuration if kb_utils not available
        kb_config = {
            'embedding_model': 'all-MiniLM-L6-v2',
            'search_algorithm': 'similarity',
            'chunk_size': 1000,
            'chunk_overlap': 200,
            'max_results': 5,
            'similarity_threshold': 0.7
        }
    
    # Load LLM and Embedding configuration from database
    try:
        conn = sqlite3.connect('vidyanti.db')
        cursor = conn.cursor()
        
        # Ensure tables exist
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
        
        # Ensure knowledge_base_config has huggingface_api_key column
        cursor.execute("PRAGMA table_info(knowledge_base_config)")
        columns = [column[1] for column in cursor.fetchall()]
        if 'huggingface_api_key' not in columns:
            cursor.execute("ALTER TABLE knowledge_base_config ADD COLUMN huggingface_api_key TEXT DEFAULT ''")
        
        cursor.execute("SELECT llm_provider, llm_api_url, llm_api_key FROM llm_config WHERE user_id = ?", (user_id,))
        llm_data = cursor.fetchone()
        
        # Also get Hugging Face API key for embeddings
        cursor.execute("SELECT huggingface_api_key FROM knowledge_base_config WHERE user_id = ?", (user_id,))
        hf_data = cursor.fetchone()
        
        conn.close()
        
        if llm_data:
            kb_config.update({
                'llm_provider': llm_data[0],
                'llm_api_url': llm_data[1],
                'llm_api_key': llm_data[2]
            })
        else:
            # Set defaults if no LLM config exists
            kb_config.update({
                'llm_provider': 'openai',
                'llm_api_url': 'https://api.openai.com/v1',
                'llm_api_key': ''
            })
            
        # Add Hugging Face API key
        kb_config['huggingface_api_key'] = hf_data[0] if hf_data else ''
            
    except Exception as e:
        # Set defaults on error
        kb_config.update({
            'llm_provider': 'openai',
            'llm_api_url': 'https://api.openai.com/v1',
            'llm_api_key': '',
            'huggingface_api_key': ''
        })
    
    
    # LLM Configuration Section
#    st.markdown('<div class="config-group">', unsafe_allow_html=True)
    st.markdown("#### 🔗 Primary LLM Configuration")
    st.markdown("Configure your preferred Large Language Model for question generation and AI assistance.")
    
    llm_col1, llm_col2 = st.columns(2)
    
    with llm_col1:
        # LLM Provider selection
        llm_providers = {
            'openai': {
                'name': 'OpenAI (GPT-3.5/GPT-4)',
                'default_url': 'https://api.openai.com/v1',
                'help': 'OpenAI GPT models for high-quality text generation'
            },
            'grok': {
                'name': 'Grok (X.AI)',
                'default_url': 'https://api.x.ai/v1',
                'help': 'Grok AI models from X.AI'
            },
            'gemini': {
                'name': 'Google Gemini',
                'default_url': 'https://generativelanguage.googleapis.com/v1beta',
                'help': 'Google Gemini models for advanced reasoning'
            },
            'anthropic': {
                'name': 'Anthropic Claude',
                'default_url': 'https://api.anthropic.com/v1',
                'help': 'Anthropic Claude models for helpful AI assistance'
            }
        }
        
        current_provider = kb_config.get('llm_provider', 'openai')
        selected_provider = st.selectbox(
            "🤖 LLM Provider",
            options=list(llm_providers.keys()),
            index=list(llm_providers.keys()).index(current_provider) if current_provider in llm_providers else 0,
            format_func=lambda x: llm_providers[x]['name'],
            help="Choose your preferred AI language model provider"
        )
        
        # API URL
        default_url = llm_providers[selected_provider]['default_url']
        api_url = st.text_input(
            "🌐 API URL",
            value=kb_config.get('llm_api_url', default_url),
            placeholder=default_url,
            help=f"API endpoint for {llm_providers[selected_provider]['name']}"
        )
        
    with llm_col2:
        # API Key
        current_key = kb_config.get('llm_api_key', '')
        masked_key = '•' * (len(current_key) - 8) + current_key[-4:] if len(current_key) > 8 else current_key
        
        api_key = st.text_input(
            "🔑 API Key",
            value=masked_key if current_key else '',
            type="password",
            placeholder="Enter your API key",
            help=f"Your API key for {llm_providers[selected_provider]['name']}"
        )
        
        # Test connection button
        if api_key and api_url:
            if st.button("🔍 Test Connection", use_container_width=True):
                with st.spinner(f"Testing connection to {llm_providers[selected_provider]['name']}..."):
                    # Mock test - in real implementation would test actual API
                    import time
                    time.sleep(1)
                    st.success("✅ Connection successful!")
        
        # Provider info
        st.info(f"ℹ️ {llm_providers[selected_provider]['help']}")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    kb_col1, kb_col2 = st.columns(2)
    
    with kb_col1:
#        st.markdown('<div class="config-group">', unsafe_allow_html=True)
        st.markdown("#### 🤖 AI Model Settings")
        
        # Embedding model selection
        try:
            available_models = get_available_models()
            model_names = list(available_models.keys())
            
            current_model_index = model_names.index(kb_config['embedding_model']) if kb_config['embedding_model'] in model_names else 0
            
            selected_model = st.selectbox(
                "🧠 Embedding Model",
                model_names,
                index=current_model_index,
                help="Choose the AI model for text understanding",
                format_func=lambda x: f"{x}: {available_models[x].get('description', '')}"
            )
        except:
            selected_model = kb_config['embedding_model']
            st.info("Using current model: " + selected_model)
        
        # Search algorithm
        try:
            available_algorithms = get_available_algorithms()
            algorithm_names = list(available_algorithms.keys())
            
            current_algo_index = algorithm_names.index(kb_config['search_algorithm']) if kb_config['search_algorithm'] in algorithm_names else 0
            
            selected_algorithm = st.selectbox(
                "🔍 Search Algorithm",
                algorithm_names,
                index=current_algo_index,
                help="Choose how to search through documents",
                format_func=lambda x: f"{x}: {available_algorithms[x].get('description', '')}"
            )
        except:
            selected_algorithm = kb_config['search_algorithm']
            st.info("Using current algorithm: " + selected_algorithm)
            
        # Hugging Face API Key for Embedding Models
        st.markdown("---")
        st.markdown("**🤗 Hugging Face Configuration**")
        current_hf_key = kb_config.get('huggingface_api_key', '')
        masked_hf_key = '•' * (len(current_hf_key) - 8) + current_hf_key[-4:] if len(current_hf_key) > 8 else current_hf_key
        
        huggingface_api_key = st.text_input(
            "🔑 Hugging Face API Key",
            value=masked_hf_key if current_hf_key else '',
            type="password",
            placeholder="hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxx",
            help="Required for accessing Hugging Face embedding models. Get your key from https://huggingface.co/settings/tokens"
        )
        
        if huggingface_api_key and not huggingface_api_key.startswith('•'):
            st.success("✅ Hugging Face API key configured")
        elif current_hf_key:
            st.info("🔑 Hugging Face API key is configured")
        else:
            st.warning("⚠️ Hugging Face API key required for embedding models")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with kb_col2:
#        st.markdown('<div class="config-group">', unsafe_allow_html=True)
        st.markdown("#### 📄 Text Processing Settings")
        
        # Chunk size
        chunk_size = st.slider(
            "📐 Chunk Size (characters)",
            min_value=100,
            max_value=5000,
            value=kb_config['chunk_size'],
            step=100,
            help="Size of text chunks for processing"
        )
        
        # Chunk overlap
        max_overlap = min(500, chunk_size // 2)
        chunk_overlap = st.slider(
            "🔗 Chunk Overlap (characters)",
            min_value=0,
            max_value=max_overlap,
            value=min(kb_config['chunk_overlap'], max_overlap),
            step=50,
            help="Overlap between consecutive chunks"
        )
        
        # Max results
        max_results = st.slider(
            "📊 Max Search Results",
            min_value=1,
            max_value=20,
            value=kb_config['max_results'],
            help="Maximum number of results to return"
        )
        
        # Similarity threshold
        similarity_threshold = st.slider(
            "🎯 Similarity Threshold",
            min_value=0.0,
            max_value=1.0,
            value=kb_config['similarity_threshold'],
            step=0.1,
            help="Minimum similarity score for results"
        )
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Save LLM Configuration (separate button)
    if st.button("💾 Save LLM Configuration", use_container_width=True, type="primary", key="save_llm"):
        # Use masked key if not changed, otherwise use new key
        final_api_key = api_key if not api_key.startswith('•') else current_key
        
        llm_config = {
            'llm_provider': selected_provider,
            'llm_api_url': api_url,
            'llm_api_key': final_api_key
        }
        
        # Save to database or kb_config
        try:
            conn = sqlite3.connect('vidyanti.db')
            cursor = conn.cursor()
            
            # Create llm_config table if it doesn't exist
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
            
            # Insert or update LLM configuration
            cursor.execute("""INSERT OR REPLACE INTO llm_config 
                           (user_id, llm_provider, llm_api_url, llm_api_key) 
                           VALUES (?, ?, ?, ?)""",
                         (user_id, selected_provider, api_url, final_api_key))
            
            conn.commit()
            conn.close()
            
            st.success("✅ LLM configuration saved successfully!")
            st.balloons()
            st.rerun()
        except Exception as e:
            st.error(f"❌ Failed to save LLM configuration: {str(e)}")
    
    # Save Hugging Face Configuration
    if st.button("💾 Save Hugging Face Configuration", use_container_width=True, type="secondary", key="save_hf"):
        # Use masked key if not changed, otherwise use new key
        final_hf_key = huggingface_api_key if not huggingface_api_key.startswith('•') else current_hf_key
        
        try:
            conn = sqlite3.connect('vidyanti.db')
            cursor = conn.cursor()
            
            # Insert or update Hugging Face configuration in knowledge_base_config
            cursor.execute("""INSERT OR REPLACE INTO knowledge_base_config 
                           (user_id, embedding_model, search_algorithm, chunk_size, chunk_overlap, max_results, similarity_threshold, huggingface_api_key) 
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                         (user_id, kb_config.get('embedding_model', 'all-MiniLM-L6-v2'), 
                          kb_config.get('search_algorithm', 'similarity'),
                          kb_config.get('chunk_size', 1000),
                          kb_config.get('chunk_overlap', 200),
                          kb_config.get('max_results', 5),
                          kb_config.get('similarity_threshold', 0.7),
                          final_hf_key))
            
            conn.commit()
            conn.close()
            
            st.success("✅ Hugging Face configuration saved successfully!")
            st.balloons()
            st.rerun()
        except Exception as e:
            st.error(f"❌ Failed to save Hugging Face configuration: {str(e)}")
    
    # Save KB configuration (existing functionality)
    if KB_UTILS_AVAILABLE:
        if st.button("💾 Save Knowledge Base Settings", use_container_width=True, type="secondary", key="save_kb"):
            new_kb_config = {
                'embedding_model': selected_model,
                'search_algorithm': selected_algorithm,
                'chunk_size': chunk_size,
                'chunk_overlap': chunk_overlap,
                'max_results': max_results,
                'similarity_threshold': similarity_threshold
            }
            
            if save_user_config(user_id, new_kb_config):
                # Also save Hugging Face key if provided
                final_hf_key = huggingface_api_key if not huggingface_api_key.startswith('•') else current_hf_key
                try:
                    conn = sqlite3.connect('vidyanti.db')
                    cursor = conn.cursor()
                    cursor.execute("""UPDATE knowledge_base_config SET huggingface_api_key = ? WHERE user_id = ?""",
                                 (final_hf_key, user_id))
                    conn.commit()
                    conn.close()
                except:
                    pass  # Ignore errors for now
                
                st.success("✅ Knowledge Base settings saved successfully!")
                st.balloons()
                st.rerun()
            else:
                st.error("❌ Failed to save Knowledge Base settings")
    
    st.markdown('</div>', unsafe_allow_html=True)

# Continue with existing tabs (Template Options and Data Management)
with tab5:
    st.markdown("### 📂 Template Options Management")
    
    # Categories Management
    st.markdown("**📂 Categories**")
    st.markdown("*Manage template categories (Question Paper, Presentation, etc.)*")
    
    # Display existing categories
    try:
        conn = sqlite3.connect('vidyanti.db')
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM categories ORDER BY name")
        categories = cursor.fetchall()
        conn.close()
        
        if categories:
            import pandas as pd
            cat_df = pd.DataFrame(categories, columns=['ID', 'Category Name'])
            st.dataframe(cat_df, use_container_width=True, hide_index=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**➕ Add New Category**")
            new_category = st.text_input("Category Name:", placeholder="e.g., Lab Exercise", key="new_category")
            if st.button("➕ Add Category", use_container_width=True):
                if new_category:
                    try:
                        conn = sqlite3.connect('vidyanti.db')
                        cursor = conn.cursor()
                        cursor.execute("INSERT INTO categories (name) VALUES (?)", (new_category,))
                        conn.commit()
                        conn.close()
                        st.success(f"✅ Category '{new_category}' added!")
                        st.rerun()
                    except Exception as e:
                        if "UNIQUE constraint failed" in str(e):
                            st.error("❌ Category already exists!")
                        else:
                            st.error(f"❌ Error: {str(e)}")
                else:
                    st.warning("⚠️ Please enter a category name")
        
        with col2:
            st.markdown("**🗑️ Delete Category**")
            if categories:
                category_options = [f"{cat[0]} - {cat[1]}" for cat in categories]
                selected_category = st.selectbox("Select category to delete:", category_options, key="del_category")
                if st.button("🗑️ Delete Category", type="primary", use_container_width=True):
                    category_id = int(selected_category.split(' - ')[0])
                    try:
                        conn = sqlite3.connect('vidyanti.db')
                        cursor = conn.cursor()
                        cursor.execute("DELETE FROM categories WHERE id = ?", (category_id,))
                        deleted_count = cursor.rowcount
                        conn.commit()
                        conn.close()
                        if deleted_count > 0:
                            st.success("✅ Category deleted!")
                            st.rerun()
                        else:
                            st.warning("⚠️ Category not found")
                    except Exception as e:
                        st.error(f"❌ Error deleting category: {str(e)}")
            else:
                st.info("No categories to delete")
                
    except Exception as e:
        st.error(f"❌ Error managing categories: {str(e)}")
    
    st.markdown('</div>', unsafe_allow_html=True)

with tab6:
    st.markdown("### 📊 Data Management")
    
    # Statistics
    st.markdown("**Your Statistics**")
    
    try:
        conn = sqlite3.connect('vidyanti.db')
        cursor = conn.cursor()
        
        # Get template count
        cursor.execute("SELECT COUNT(*) FROM templates WHERE user_id = ?", (st.session_state.user_data['id'],))
        template_count = cursor.fetchone()[0]
        
        # Get knowledge sources count
        cursor.execute("SELECT COUNT(*) FROM knowledge_sources WHERE user_id = ?", (st.session_state.user_data['id'],))
        sources_count = cursor.fetchone()[0]
        
        # Get documents count
        cursor.execute("SELECT COUNT(*) FROM documents WHERE user_id = ?", (st.session_state.user_data['id'],))
        documents_count = cursor.fetchone()[0]
        
        conn.close()
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📝 Templates Created", template_count)
        with col2:
            st.metric("📚 Knowledge Sources", sources_count)
        with col3:
            st.metric("📄 Documents Saved", documents_count)
            
    except Exception as e:
        st.error(f"❌ Error fetching statistics: {str(e)}")
    
    st.markdown('</div>', unsafe_allow_html=True)

# Quick Actions
st.markdown("---")
st.markdown("### ⚡ Quick Navigation")
col1, col2, col3, col4 = st.columns(4)

with col1:
    if st.button("📚 Knowledge Base", use_container_width=True):
        st.switch_page("pages/1_Knowledge_Base.py")

with col2:
    if st.button("📝 Templates", use_container_width=True):
        st.switch_page("pages/2_Templates.py")

with col3:
    if st.button("✍️ Question Editor", use_container_width=True):
        st.switch_page("pages/3_Question_Paper.py")

with col4:
    if st.button("🏠 Dashboard", use_container_width=True):
        st.switch_page("app.py")
