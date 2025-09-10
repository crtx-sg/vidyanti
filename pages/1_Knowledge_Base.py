import streamlit as st
import sqlite3
import pandas as pd
from kb_utils import (
    process_and_store_pdf, query_knowledge_base, get_all_sources, delete_source,
    get_user_config, save_user_config, get_available_models, get_available_algorithms,
    get_user_tags, add_user_tag, initialize_user_tags
)
from database import initialize_database
import sys
sys.path.append('/home/sganesh/crtx/eduqp/vidyanti')
from common.navigation import render_compact_navigation

st.set_page_config(page_title="Knowledge Base - Vidyanti - AI assisted tool for Teachers", layout="wide", page_icon="📚")

# Authentication Check
if not st.session_state.get('authenticated'):
    st.error("🔒 Please log in to access this page.")
    if st.button("Go to Login"):
        st.switch_page("app.py")
    st.stop()

# Enhanced CSS
st.markdown("""
<style>
    .kb-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
    }
    .source-card {
        background: white;
        border: 1px solid #e1e5e9;
        border-radius: 10px;
        padding: 1rem;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .config-section {
        background: #f8f9fa;
        border-radius: 10px;
        padding: 1.5rem;
        margin: 1rem 0;
        border-left: 4px solid #667eea;
    }
    .upload-area {
        border: 2px dashed #667eea;
        border-radius: 10px;
        padding: 2rem;
        text-align: center;
        background: #f8f9fa;
        margin: 1rem 0;
    }
    .tag-badge {
        display: inline-block;
        background: #667eea;
        color: white;
        padding: 0.25rem 0.5rem;
        border-radius: 12px;
        font-size: 0.75rem;
        margin: 0.125rem;
    }
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid #e1e5e9;
        text-align: center;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #667eea;
    }
    .metric-label {
        color: #666;
        font-size: 0.875rem;
    }
    .search-result {
        background: white;
        border: 1px solid #e1e5e9;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
        border-left: 4px solid #667eea;
    }
    .similarity-score {
        background: #e3f2fd;
        color: #1565c0;
        padding: 0.25rem 0.5rem;
        border-radius: 4px;
        font-size: 0.75rem;
        font-weight: bold;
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

# Header
st.markdown("""
<div class="kb-header">
    <h1>📚 Knowledge Base</h1>
    <p>Upload documents, configure AI models, and query your knowledge repository</p>
</div>
""", unsafe_allow_html=True)

# Initialize user tags if first time
user_id = st.session_state.user_data['id']
user_tags = get_user_tags(user_id)
if not user_tags:
    initialize_user_tags(user_id)
    user_tags = get_user_tags(user_id)

# Get user configuration
user_config = get_user_config(user_id)

# Add sidebar navigation
with st.sidebar:
    render_compact_navigation()

# Create tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📤 Upload", "🔧 Configuration", "🏷️ Tags", "📊 Sources", "🔍 Query"])

# Tab 1: Upload Documents
with tab1:
    st.markdown("### 📤 Upload Documents")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
#        st.markdown('<div class="upload-area">', unsafe_allow_html=True)
        
        # File upload
        uploaded_file = st.file_uploader(
            "Upload PDF Document",
            type=['pdf'],
            help="Upload PDF files to add to your knowledge base"
        )
        
        if uploaded_file:
            st.success(f"📄 File selected: {uploaded_file.name}")
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Document details
        st.markdown("#### 📝 Document Details")
        
        doc_name = st.text_input("📛 Document Name", value=uploaded_file.name if uploaded_file else "", key="doc_name")
        collection_name = st.text_input("📁 Collection Name", value="general", key="collection_name")
        
        # Keywords input
        keywords = st.text_input(
            "🔑 Keywords (comma-separated)",
            help="Add relevant keywords to improve search accuracy",
            placeholder="e.g., mathematics, algebra, equations"
        )
        
        # Description
        description = st.text_area(
            "📄 Description", 
            help="Brief description of the document content",
            placeholder="Describe what this document contains..."
        )
    
    with col2:
        st.markdown("#### 🏷️ Tags")
        
        # Display available tags
        available_tags = [tag["name"] for tag in user_tags]
        selected_tags = st.multiselect(
            "Select Tags",
            available_tags,
            help="Choose relevant tags for this document"
        )
        
        # Add new tag
        with st.expander("➕ Add New Tag"):
            new_tag_name = st.text_input("Tag Name", key="new_tag")
            new_tag_color = st.color_picker("Tag Color", "#667eea", key="new_tag_color")
            
            if st.button("➕ Add Tag", key="add_tag_btn"):
                if new_tag_name:
                    if add_user_tag(user_id, new_tag_name, new_tag_color):
                        st.success(f"✅ Tag '{new_tag_name}' added!")
                        st.rerun()
                    else:
                        st.error("❌ Failed to add tag")
                else:
                    st.warning("Please enter a tag name")
        
        # Current configuration summary
        st.markdown("#### ⚙️ Current Settings")
        st.info(f"""
        **Model:** {user_config['embedding_model']}
        **Algorithm:** {user_config['search_algorithm']}
        **Chunk Size:** {user_config['chunk_size']}
        **Overlap:** {user_config['chunk_overlap']}
        """)
    
    # Upload button
    if st.button("🚀 Process & Upload Document", type="primary", disabled=not uploaded_file):
        if uploaded_file and doc_name:
            with st.spinner("Processing document..."):
                # Convert selected tags to string
                tags_str = ", ".join(selected_tags)
                
                # Process the PDF
                success, message = process_and_store_pdf(
                    uploaded_file.getvalue(),
                    collection_name,
                    doc_name,
                    user_id,
                    keywords=keywords,
                    tags=tags_str,
                    description=description,
                    config=user_config
                )
                
                if success:
                    st.success(f"✅ {message}")
                    st.balloons()
                    st.rerun()
                else:
                    st.error(f"❌ {message}")
        else:
            st.warning("Please upload a file and provide a document name")

# Tab 2: Configuration
with tab2:
    st.markdown("### 🔧 Knowledge Base Configuration")
    
    config_col1, config_col2 = st.columns(2)
    
    with config_col1:
#        st.markdown('<div class="config-section">', unsafe_allow_html=True)
        st.markdown("#### 🤖 AI Model Settings")
        
        # Embedding model selection
        available_models = get_available_models()
        model_names = list(available_models.keys())
        model_descriptions = [f"{name}: {info.get('description', '')}" for name, info in available_models.items()]
        
        current_model_index = model_names.index(user_config['embedding_model']) if user_config['embedding_model'] in model_names else 0
        
        selected_model = st.selectbox(
            "🧠 Embedding Model",
            model_names,
            index=current_model_index,
            help="Choose the AI model for text understanding",
            format_func=lambda x: f"{x}: {available_models[x].get('description', '')}"
        )
        
        # Search algorithm
        available_algorithms = get_available_algorithms()
        algorithm_names = list(available_algorithms.keys())
        
        current_algo_index = algorithm_names.index(user_config['search_algorithm']) if user_config['search_algorithm'] in algorithm_names else 0
        
        selected_algorithm = st.selectbox(
            "🔍 Search Algorithm",
            algorithm_names,
            index=current_algo_index,
            help="Choose how to search through documents",
            format_func=lambda x: f"{x}: {available_algorithms[x].get('description', '')}"
        )
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with config_col2:
#        st.markdown('<div class="config-section">', unsafe_allow_html=True)
        st.markdown("#### 📄 Text Processing Settings")
        
        # Chunk size
        chunk_size = st.slider(
            "📐 Chunk Size (characters)",
            min_value=100,
            max_value=5000,
            value=user_config['chunk_size'],
            step=100,
            help="Size of text chunks for processing"
        )
        
        # Chunk overlap
        max_overlap = min(500, chunk_size // 2)
        chunk_overlap = st.slider(
            "🔗 Chunk Overlap (characters)",
            min_value=0,
            max_value=max_overlap,
            value=min(user_config['chunk_overlap'], max_overlap),
            step=50,
            help="Overlap between consecutive chunks"
        )
        
        # Max results
        max_results = st.slider(
            "📊 Max Search Results",
            min_value=1,
            max_value=20,
            value=user_config['max_results'],
            help="Maximum number of results to return"
        )
        
        # Similarity threshold
        similarity_threshold = st.slider(
            "🎯 Similarity Threshold",
            min_value=0.0,
            max_value=1.0,
            value=user_config['similarity_threshold'],
            step=0.1,
            help="Minimum similarity score for results"
        )
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Save configuration
    if st.button("💾 Save Configuration", type="primary"):
        new_config = {
            'embedding_model': selected_model,
            'search_algorithm': selected_algorithm,
            'chunk_size': chunk_size,
            'chunk_overlap': chunk_overlap,
            'max_results': max_results,
            'similarity_threshold': similarity_threshold
        }
        
        if save_user_config(user_id, new_config):
            st.success("✅ Configuration saved successfully!")
            st.rerun()
        else:
            st.error("❌ Failed to save configuration")

# Tab 3: Tag Management
with tab3:
    st.markdown("### 🏷️ Tag Management")
    
    # Display existing tags
    if user_tags:
        st.markdown("#### Current Tags")
        
        # Create a grid of tags
        cols = st.columns(4)
        for i, tag in enumerate(user_tags):
            with cols[i % 4]:
                st.markdown(f"""
                <div style="background: {tag['color']}; color: white; padding: 0.5rem; border-radius: 8px; text-align: center; margin: 0.25rem 0;">
                    <strong>{tag['name'].title()}</strong>
                </div>
                """, unsafe_allow_html=True)
    
    # Tag statistics
    st.markdown("#### 📊 Tag Usage")
    try:
        conn = sqlite3.connect('vidyanti.db')
        cursor = conn.cursor()
        
        # Get tag usage statistics
        cursor.execute("""
            SELECT 
                TRIM(value) as tag_name,
                COUNT(*) as usage_count
            FROM knowledge_sources,
            json_each('["' || REPLACE(REPLACE(tags, ',', '","'), ' ', '') || '"]')
            WHERE user_id = ? AND tags IS NOT NULL AND tags != ''
            GROUP BY TRIM(value)
            ORDER BY usage_count DESC
        """, (user_id,))
        
        tag_stats = cursor.fetchall()
        conn.close()
        
        if tag_stats:
            tag_df = pd.DataFrame(tag_stats, columns=['Tag', 'Usage Count'])
            st.dataframe(tag_df, use_container_width=True, hide_index=True)
        else:
            st.info("No tag usage data available yet. Upload some documents first!")
            
    except Exception as e:
        st.info("Tag statistics will be available after uploading documents.")

# Tab 4: Sources Management
with tab4:
    st.markdown("### 📊 Knowledge Sources")
    
    # Get all sources for the user
    sources = get_all_sources(user_id)
    
    if sources:
        # Create DataFrame
        df_data = []
        for source in sources:
            df_data.append({
                'ID': source[0],
                'Collection': source[1],
                'Type': source[2],
                'Document': source[3],
                'Status': source[4],
                'Keywords': source[5] or 'None',
                'Tags': source[6] or 'None',
                'Description': (source[7] or 'No description')[:50] + '...' if source[7] and len(source[7]) > 50 else (source[7] or 'No description'),
                'Created': source[8]
            })
        
        df = pd.DataFrame(df_data)
        
        # Display metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown("""
            <div class="metric-card">
                <div class="metric-value">{}</div>
                <div class="metric-label">Total Sources</div>
            </div>
            """.format(len(sources)), unsafe_allow_html=True)
        
        with col2:
            active_count = len([s for s in sources if s[4] == 'Active'])
            st.markdown("""
            <div class="metric-card">
                <div class="metric-value">{}</div>
                <div class="metric-label">Active Sources</div>
            </div>
            """.format(active_count), unsafe_allow_html=True)
        
        with col3:
            collections = set([s[1] for s in sources])
            st.markdown("""
            <div class="metric-card">
                <div class="metric-value">{}</div>
                <div class="metric-label">Collections</div>
            </div>
            """.format(len(collections)), unsafe_allow_html=True)
        
        with col4:
            # Count total tags
            all_tags = []
            for source in sources:
                if source[6]:  # tags column
                    tags = [tag.strip() for tag in source[6].split(',')]
                    all_tags.extend(tags)
            unique_tags = len(set(all_tags))
            st.markdown("""
            <div class="metric-card">
                <div class="metric-value">{}</div>
                <div class="metric-label">Unique Tags</div>
            </div>
            """.format(unique_tags), unsafe_allow_html=True)
        
        # Display sources table
        st.markdown("#### 📋 Source Details")
        
        # Add selection for deletion
        selected_sources = st.multiselect(
            "Select sources to delete:",
            options=df['ID'].tolist(),
            format_func=lambda x: f"ID {x}: {df[df['ID']==x]['Document'].iloc[0]}"
        )
        
        if st.button("🗑️ Delete Selected Sources", type="secondary"):
            if selected_sources:
                deleted_count = 0
                for source_id in selected_sources:
                    if delete_source(source_id, user_id):
                        deleted_count += 1
                
                if deleted_count > 0:
                    st.success(f"✅ Deleted {deleted_count} sources!")
                    st.rerun()
                else:
                    st.error("❌ Failed to delete sources")
            else:
                st.warning("Please select sources to delete")
        
        # Display the dataframe
        st.dataframe(df, use_container_width=True, hide_index=True)
        
    else:
        st.info("📭 No knowledge sources found. Upload some documents to get started!")

# Tab 5: Query Knowledge Base
with tab5:
    st.markdown("### 🔍 Query Knowledge Base")
    
    if sources:
        query_col1, query_col2 = st.columns([2, 1])
        
        with query_col1:
            # Query input
            query_text = st.text_area(
                "🔍 Enter your question:",
                height=100,
                placeholder="e.g., What are the key concepts in algebra?"
            )
            
            # Collection filter
            collections = list(set([s[1] for s in sources]))
            selected_collection = st.selectbox(
                "📁 Search in Collection:",
                ["All Collections"] + collections
            )
        
        with query_col2:
            st.markdown("#### 🎯 Search Filters")
            
            # Tag filter
            all_source_tags = []
            for source in sources:
                if source[6]:  # tags column
                    tags = [tag.strip() for tag in source[6].split(',')]
                    all_source_tags.extend(tags)
            unique_source_tags = list(set(all_source_tags))
            
            selected_tag_filter = st.multiselect(
                "🏷️ Filter by Tags:",
                unique_source_tags
            )
            
            # Number of results
            num_results = st.slider("📊 Number of Results:", 1, 10, user_config['max_results'])
        
        # Search button
        if st.button("🔍 Search Knowledge Base", type="primary"):
            if query_text.strip():
                with st.spinner("Searching knowledge base..."):
                    # Use the first collection if "All Collections" is selected
                    # In a full implementation, you'd search across all collections
                    search_collection = collections[0] if selected_collection == "All Collections" else selected_collection
                    
                    try:
                        results = query_knowledge_base(
                            search_collection,
                            query_text,
                            user_id,
                            n_results=num_results,
                            tags_filter=selected_tag_filter if selected_tag_filter else None
                        )
                        
                        if results:
                            st.markdown(f"#### 📋 Search Results ({len(results)} found)")
                            
                            for i, result in enumerate(results):
                                st.markdown(f"""
                                <div class="search-result">
                                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                                        <strong>Result {i+1}</strong>
                                        <span class="similarity-score">{result['similarity']:.2%} match</span>
                                    </div>
                                    <p>{result['content']}</p>
                                    <div style="font-size: 0.8rem; color: #666;">
                                        <strong>Document:</strong> {result['metadata'].get('document_name', 'Unknown')}<br>
                                        <strong>Keywords:</strong> {result['metadata'].get('keywords', 'None')}<br>
                                        <strong>Tags:</strong> {result['metadata'].get('tags', 'None')}
                                    </div>
                                </div>
                                """, unsafe_allow_html=True)
                        else:
                            st.warning("🔍 No results found. Try different keywords or adjust your search filters.")
                            
                    except Exception as e:
                        st.error(f"❌ Search error: {str(e)}")
            else:
                st.warning("Please enter a search query")
    else:
        st.info("📭 No knowledge sources available. Upload documents first to enable searching!")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 1rem;">
    💡 <strong>Tip:</strong> Use descriptive keywords and tags when uploading documents to improve search accuracy!
</div>
""", unsafe_allow_html=True)
