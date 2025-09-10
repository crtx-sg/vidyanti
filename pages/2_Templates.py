import streamlit as st
import sqlite3
import pandas as pd

# Safe import for streamlit-ace
try:
    from streamlit_ace import st_ace
    ACE_AVAILABLE = True
except ImportError:
    ACE_AVAILABLE = False
import sys
sys.path.append('/home/sganesh/crtx/eduqp/vidyanti')
from common.markdown_help import render_markdown_help
from common.navigation import render_compact_navigation

st.set_page_config(page_title="Templates - Vidyanti - AI assisted tool for Teachers", layout="wide", page_icon="📝")

# Authentication Check
if not st.session_state.get('authenticated'):
    st.error("🔒 Please log in to access this page.")
    if st.button("Go to Login"):
        st.switch_page("app.py")
    st.stop()

# Custom CSS
st.markdown("""
<style>
    .template-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
    }
    .template-card {
        background: white;
        border: 1px solid #e1e5e9;
        border-radius: 10px;
        padding: 1rem;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .preview-area {
        border: 1px solid #e1e5e9;
        border-radius: 10px;
        padding: 1rem;
        background: white;
        min-height: 300px;
        max-height: 400px;
        overflow-y: auto;
        overflow-x: hidden;
        color: #2d3748;
    }
    .template-preview h1, .template-preview h2, .template-preview h3, .template-preview h4, .template-preview h5, .template-preview h6 {
        color: #1a202c !important;
        font-weight: bold;
        margin: 1rem 0 0.5rem 0;
    }
    .template-preview p {
        color: #2d3748 !important;
        margin: 0.5rem 0;
    }
    .template-preview strong {
        color: #1a202c !important;
        font-weight: bold;
    }
    .template-preview ul, .template-preview ol {
        color: #2d3748 !important;
        padding-left: 1.5rem;
    }
    .template-preview li {
        color: #2d3748 !important;
        margin: 0.25rem 0;
    }
    .template-preview table {
        width: 100%;
        border-collapse: collapse;
        margin: 1rem 0;
    }
    .template-preview th, .template-preview td {
        border: 1px solid #cbd5e0;
        padding: 0.5rem;
        text-align: left;
        color: #2d3748 !important;
    }
    .template-preview th {
        background-color: #f7fafc;
        font-weight: bold;
        color: #1a202c !important;
    }
    .template-preview code {
        background-color: #f7fafc;
        color: #d53f8c !important;
        padding: 0.1rem 0.3rem;
        border-radius: 3px;
        font-family: monospace;
    }
    .template-preview pre {
        background-color: #f7fafc;
        color: #2d3748 !important;
        padding: 1rem;
        border-radius: 5px;
        overflow-x: auto;
    }
    .template-preview hr {
        border: none;
        height: 2px;
        background-color: #e2e8f0;
        margin: 1rem 0;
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
<div class="template-header">
    <h1>📝 Template Management</h1>
    <p>Create and manage reusable templates for question papers and presentations</p>
</div>
""", unsafe_allow_html=True)

# Initialize session state for template content
if 'template_content' not in st.session_state:
    st.session_state.template_content = ""

# Sidebar for template tools and actions
with st.sidebar:
    # Add compact navigation
    render_compact_navigation()
    
    
    # Template presets
    st.markdown("**🎨 Template Presets**")
    
    # Sync template files with database
    def sync_template_files_to_database():
        """Ensure all template files have corresponding database entries"""
        try:
            import os
            import glob
            templates_dir = os.path.join(os.path.dirname(__file__), '..', 'templates')
            
            if not os.path.exists(templates_dir):
                return
            
            conn = sqlite3.connect('vidyanti.db')
            cursor = conn.cursor()
            
            # Get all existing template files from database
            cursor.execute("SELECT file_name FROM templates WHERE file_name IS NOT NULL")
            db_files = {row[0] for row in cursor.fetchall()}
            
            # Get all .md files from templates directory
            template_files = glob.glob(os.path.join(templates_dir, '*.md'))
            
            for file_path in template_files:
                filename = os.path.basename(file_path)
                
                if filename not in db_files:
                    # File exists but no database entry - create one
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                        
                        # Create display name from filename
                        display_name = filename
                        if filename.startswith('tpl_'):
                            display_name = filename[4:]  # Remove 'tpl_' prefix
                        if display_name.endswith('.md'):
                            display_name = display_name[:-3]  # Remove '.md' suffix
                        display_name = display_name.replace('_', ' ').title()
                        
                        # Insert into database with default values
                        cursor.execute("""INSERT INTO templates 
                                       (user_id, name, source, category, status, content, file_name, updated_at) 
                                       VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'))""",
                                     (st.session_state.user_data['id'], display_name, "Custom", 
                                      "Question Paper", "Active", content, filename))
                    except Exception as e:
                        st.warning(f"Error syncing template file {filename}: {str(e)}")
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            st.error(f"Error syncing template files: {str(e)}")
    
    # Run sync before loading templates
    sync_template_files_to_database()
    
    # Load templates from database
    def load_templates():
        predefined_templates = {}
        template_metadata = {}
        
        try:
            conn = sqlite3.connect('vidyanti.db')
            cursor = conn.cursor()
            
            # Get all templates from database (any status)
            cursor.execute("""SELECT name, content, status, source, category FROM templates 
                           WHERE user_id = ? 
                           ORDER BY 
                             CASE WHEN name = 'Blank Template' THEN 0 ELSE 1 END,
                             name""",
                         (st.session_state.user_data['id'],))
            
            templates_data = cursor.fetchall()
            conn.close()
            
            for name, content, status, source, category in templates_data:
                # Add status indicator to name for non-Active templates
                if status != "Active":
                    display_name = f"{name} [{status}]"
                else:
                    display_name = name
                predefined_templates[display_name] = content
                template_metadata[display_name] = {
                    'name': name,
                    'status': status,
                    'source': source,
                    'category': category
                }
                
            # Add blank template if not present
            if not any('Blank Template' in name for name in predefined_templates.keys()):
                predefined_templates = {"Blank Template": "", **predefined_templates}
                template_metadata["Blank Template"] = {
                    'name': 'Blank Template',
                    'status': 'Draft',
                    'source': 'Custom',
                    'category': 'Question Paper'
                }
                
        except Exception as e:
            st.error(f"Error loading templates from database: {str(e)}")
            predefined_templates = {"Blank Template": ""}
            template_metadata = {"Blank Template": {'name': 'Blank Template', 'status': 'Draft', 'source': 'Custom', 'category': 'Question Paper'}}
        
        return predefined_templates, template_metadata
    
    predefined_templates, template_metadata = load_templates()
    
    template_preset = st.selectbox("Choose Preset:", list(predefined_templates.keys()))
    if st.button("🔄 Load Preset", use_container_width=True):
        st.session_state.template_content = predefined_templates[template_preset]
        
        # Load template metadata to set form fields
        if template_preset in template_metadata:
            metadata = template_metadata[template_preset]
            st.session_state.loaded_template_name = metadata['name']
            st.session_state.loaded_template_status = metadata['status']
            st.session_state.loaded_template_source = metadata['source']
            st.session_state.loaded_template_category = metadata['category']
        
        # Force editor refresh by incrementing counter
        if 'template_update_counter' in st.session_state:
            st.session_state.template_update_counter += 1
        st.rerun()
    
    st.markdown("---")
    
    # Knowledge Base Query (same as Question Paper)
    st.markdown("**🧠 AI Assistant**")
    with st.expander("Query Knowledge Base"):
        st.markdown('<div class="knowledge-query">', unsafe_allow_html=True)
        query = st.text_area("Ask for help with template creation:", 
                           placeholder="e.g., 'Create a physics exam template' or 'Help with presentation structure'",
                           height=80)
        if st.button("🔍 Search Knowledge Base", use_container_width=True):
            if query:
                st.info("🔍 Searching knowledge base...")
                st.markdown("**Suggested Content:**")
                st.write("Based on your knowledge base, here are some template suggestions:")
                st.code("""Template suggestions:
1. Use clear section headings
2. Include proper instructions
3. Allocate marks appropriately""")
                st.success("💡 Use these suggestions in your template!")
            else:
                st.warning("Please enter a query")
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Use common markdown help implementation
    render_markdown_help()

# Template Properties Section (Top 1/3)
if 'editing_template_id' in st.session_state and st.session_state.editing_template_id:
    st.info(f"✏️ **Editing Mode:** You are currently editing an existing template. Click 'Save Template' to update it.")

st.markdown("### 📋 Template Properties")

# Get categories and sources from settings (with defaults)
def get_categories():
    try:
        conn = sqlite3.connect('vidyanti.db')
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM categories ORDER BY name")
        categories = [row[0] for row in cursor.fetchall()]
        conn.close()
        return categories if categories else ["Question Paper", "Presentation", "Assignment", "Quiz"]
    except:
        return ["Question Paper", "Presentation", "Assignment", "Quiz"]

def get_sources():
    try:
        conn = sqlite3.connect('vidyanti.db')
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sources ORDER BY name")
        sources = [row[0] for row in cursor.fetchall()]
        conn.close()
        return sources if sources else ["CBSE Board", "State Board", "School District", "Custom"]
    except:
        return ["CBSE Board", "State Board", "School District", "Custom"]

properties_col1, properties_col2, properties_col3, properties_col4 = st.columns([2, 1, 1, 1])

with properties_col1:
    # Use loaded template name if available
    default_name = st.session_state.get('loaded_template_name', '')
    template_name = st.text_input("📄 Template Name", value=default_name, placeholder="e.g., Physics Midterm Exam", key="template_name_input")

with properties_col2:
    available_categories = get_categories()
    # Use loaded template category if available
    default_category_index = 0
    if 'loaded_template_category' in st.session_state and st.session_state.loaded_template_category in available_categories:
        default_category_index = available_categories.index(st.session_state.loaded_template_category)
    template_category = st.selectbox("📂 Category", available_categories, index=default_category_index, key="template_category_select")

with properties_col3:
    available_sources = get_sources()
    # Use loaded template source if available
    default_source_index = 0
    if 'loaded_template_source' in st.session_state and st.session_state.loaded_template_source in available_sources:
        default_source_index = available_sources.index(st.session_state.loaded_template_source)
    template_source = st.selectbox("📚 Source", available_sources, index=default_source_index, key="template_source_select")

with properties_col4:
    status_options = ["Draft", "Active", "Obsolete"]
    # Use loaded template status if available
    default_status_index = 0
    if 'loaded_template_status' in st.session_state and st.session_state.loaded_template_status in status_options:
        default_status_index = status_options.index(st.session_state.loaded_template_status)
    template_status = st.selectbox("📊 Status", status_options, index=default_status_index, key="template_status_select")

st.markdown("---")

# Editor and Preview Section (Bottom 2/3)
editor_col1, editor_col2 = st.columns([1, 1])

with editor_col1:
    st.markdown("### 📝 Markdown Editor")
    
    # Initialize template update counter for forcing refresh
    if 'template_update_counter' not in st.session_state:
        st.session_state.template_update_counter = 0
    
    # Template Editor Implementation with streamlit-ace
    if ACE_AVAILABLE:
        template_content = st_ace(
            value=st.session_state.template_content,
            language='markdown',
            theme='github',
            key=f"template_editor_ace_{st.session_state.template_update_counter}",
            height=500,
            auto_update=False,
            wrap=True,
            placeholder="Start creating your template using Markdown syntax..."
        )
    else:
        # Fallback to text area
        template_content = st.text_area(
            label="📝 Template Content (Markdown)",
            value=st.session_state.template_content,
            height=500,
            key=f"template_editor_fallback_{st.session_state.template_update_counter}",
            help="Create your template using Markdown syntax",
            placeholder="Start creating your template using Markdown syntax..."
        )
    
    # Quick Template Elements
    st.markdown("### 🎯 Quick Template Elements")
    template_quick = st.columns(4)
    
    with template_quick[0]:
        if st.button("📋 Section Header", help="Insert section header", key="template_section", use_container_width=True):
            section_template = """<h2>Section Title</h2>
<p>Section description or instructions here.</p>"""
            st.session_state.template_content += section_template
            st.rerun()
    
    with template_quick[1]:
        if st.button("📋 Instructions Block", help="Insert instructions block", key="template_instructions", use_container_width=True):
            instructions_template = """<h3>Instructions:</h3>
<ol>
<li>First instruction</li>
<li>Second instruction</li>
<li>Third instruction</li>
</ol>"""
            st.session_state.template_content += instructions_template
            st.rerun()
    
    with template_quick[2]:
        if st.button("📊 Table Template", help="Insert table template", key="template_table", use_container_width=True):
            table_template = """<table>
<tbody>
<tr>
<td><strong>Column 1</strong></td>
<td><strong>Column 2</strong></td>
<td><strong>Column 3</strong></td>
</tr>
<tr>
<td>Data 1</td>
<td>Data 2</td>
<td>Data 3</td>
</tr>
</tbody>
</table>"""
            st.session_state.template_content += table_template
            st.rerun()
    
    with template_quick[3]:
        if st.button("✍️ Signature Block", help="Insert signature block", key="template_signature", use_container_width=True):
            signature_template = """<br><br>
<p><strong>Teacher's Name:</strong> _______________________</p>
<p><strong>Signature:</strong> _______________________</p>
<p><strong>Date:</strong> _______________________</p>"""
            st.session_state.template_content += signature_template
            st.rerun()
    
    # Update session state when content changes
    if template_content != st.session_state.template_content:
        st.session_state.template_content = template_content

with editor_col2:
    st.markdown("### 👁️ Live Preview")
    
    if template_content:
        try:
            import markdown
            # Convert markdown to HTML
            html_content = markdown.markdown(template_content, extensions=['tables', 'fenced_code'])
            
            # Wrap in styled preview container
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
                font-family: Arial, sans-serif;
                font-size: 10pt;
                line-height: 1.0;
                max-width: 100%;
                position: relative;
                color: #2d3748;
            ">
                <style>
                    .template-preview * {{
                        font-family: Arial, sans-serif !important;
                        font-size: 10pt !important;
                        line-height: 1.0 !important;
                    }}
                    .template-preview h1, .template-preview h2, .template-preview h3, .template-preview h4, .template-preview h5, .template-preview h6 {{
                        color: #1a202c !important;
                        font-weight: bold;
                        margin: 0.5rem 0 0.25rem 0;
                        line-height: 1.0 !important;
                    }}
                    .template-preview h1 {{ font-size: 14pt !important; }}
                    .template-preview h2 {{ font-size: 12pt !important; }}
                    .template-preview h3 {{ font-size: 11pt !important; }}
                    .template-preview h4, .template-preview h5, .template-preview h6 {{ font-size: 10pt !important; }}
                    .template-preview p {{
                        color: #2d3748 !important;
                        margin: 0;
                        line-height: 1.0 !important;
                    }}
                    .template-preview strong {{
                        color: #1a202c !important;
                        font-weight: bold;
                    }}
                    .template-preview ul, .template-preview ol {{
                        color: #2d3748 !important;
                        padding-left: 1.5rem;
                        margin: 0;
                    }}
                    .template-preview li {{
                        color: #2d3748 !important;
                        margin: 0;
                        line-height: 1.0 !important;
                    }}
                    .template-preview table {{
                        width: 100%;
                        border-collapse: collapse;
                        margin: 0.5rem 0;
                    }}
                    .template-preview th, .template-preview td {{
                        border: 1px solid #cbd5e0;
                        padding: 0.25rem;
                        text-align: left;
                        color: #2d3748 !important;
                        line-height: 1.0 !important;
                    }}
                    .template-preview th {{
                        background-color: #f7fafc;
                        font-weight: bold;
                        color: #1a202c !important;
                    }}
                    .template-preview code {{
                        background-color: #f7fafc;
                        color: #d53f8c !important;
                        padding: 0.1rem 0.3rem;
                        border-radius: 3px;
                        font-family: monospace !important;
                        font-size: 9pt !important;
                    }}
                    .template-preview pre {{
                        background-color: #f7fafc;
                        color: #2d3748 !important;
                        padding: 0.5rem;
                        border-radius: 5px;
                        overflow-x: auto;
                        margin: 0.5rem 0;
                        line-height: 1.0 !important;
                    }}
                    .template-preview hr {{
                        border: none;
                        height: 1px;
                        background-color: #e2e8f0;
                        margin: 0.5rem 0;
                    }}
                </style>
                <div class="template-preview" style="
                    max-width: 100%;
                    overflow-wrap: break-word;
                    word-break: break-word;
                    color: #2d3748;
                    font-family: Arial, sans-serif;
                    font-size: 10pt;
                    line-height: 1.0;
                ">
                    {html_content}
                </div>
            </div>
            """
            st.markdown(styled_preview, unsafe_allow_html=True)
        except Exception as e:
            st.error(f"Preview error: {str(e)}")
            st.text_area("Raw Content:", template_content, height=500, disabled=True)
    else:
        st.markdown('''
        <div style="
            border: 1px solid #e1e5e9;
            border-radius: 10px;
            padding: 2rem;
            background: white;
            height: 500px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #718096;
            font-style: italic;
            text-align: center;
        ">
            <div>
                📝 Template preview will appear here as you type...<br><br>
                Select a preset template or start typing to see the live preview!
            </div>
        </div>
        ''', unsafe_allow_html=True)

# Save Template Section (below Editor/Preview)
st.markdown("---")

save_col1, save_col2, save_col3 = st.columns([1, 1, 1])

with save_col1:
    if st.button("💾 Save Template", type="primary", use_container_width=True):
        if template_name and st.session_state.template_content:
            try:
                conn = sqlite3.connect('vidyanti.db')
                cursor = conn.cursor()
                
                # Create filename for Active templates
                template_filename = None
                if template_status == "Active":
                    # Create safe filename
                    safe_name = "".join(c for c in template_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
                    safe_name = safe_name.replace(' ', '_').lower()
                    template_filename = f"tmpl_{safe_name}.md"
                
                # Check if we're editing an existing template
                if 'editing_template_id' in st.session_state and st.session_state.editing_template_id:
                    # Update existing template
                    cursor.execute("""UPDATE templates 
                                   SET name = ?, source = ?, category = ?, status = ?, content = ?, file_name = ?, updated_at = datetime('now')
                                   WHERE id = ? AND user_id = ?""",
                                 (template_name, template_source, template_category, template_status, 
                                  st.session_state.template_content, template_filename, st.session_state.editing_template_id, 
                                  st.session_state.user_data['id']))
                    st.success(f"✅ Template '{template_name}' updated successfully!")
                else:
                    # Create new template
                    cursor.execute("""INSERT INTO templates 
                                   (user_id, name, source, category, status, content, file_name, updated_at) 
                                   VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'))""",
                                 (st.session_state.user_data['id'], template_name, template_source, 
                                  template_category, template_status, st.session_state.template_content, template_filename))
                    st.success(f"✅ Template '{template_name}' created successfully!")
                
                # Save Active templates to file
                if template_status == "Active" and template_filename:
                    try:
                        import os
                        templates_dir = os.path.join(os.path.dirname(__file__), '..', 'templates')
                        os.makedirs(templates_dir, exist_ok=True)
                        file_path = os.path.join(templates_dir, template_filename)
                        
                        with open(file_path, 'w', encoding='utf-8') as f:
                            f.write(st.session_state.template_content)
                        
                        st.success(f"📁 Template file saved: {template_filename}")
                    except Exception as e:
                        st.warning(f"⚠️ Template saved to database but file save failed: {str(e)}")
                
                conn.commit()
                conn.close()
                
                # Clear loaded template data after saving
                for key in ['loaded_template_name', 'loaded_template_category', 'loaded_template_source', 
                           'loaded_template_status', 'editing_template_id']:
                    if key in st.session_state:
                        del st.session_state[key]
                st.balloons()
            except Exception as e:
                st.error(f"❌ Error saving template: {str(e)}")
        else:
            st.warning("⚠️ Please provide template name and content.")

with save_col2:
    if st.button("📄 New Template", use_container_width=True, type="secondary"):
        # Clear all loaded template data to start fresh
        for key in ['loaded_template_name', 'loaded_template_category', 'loaded_template_source', 
                   'loaded_template_status', 'editing_template_id']:
            if key in st.session_state:
                del st.session_state[key]
        
        # Clear editor content
        st.session_state.template_content = ""
        
        # Force template editor refresh
        if 'template_update_counter' in st.session_state:
            st.session_state.template_update_counter += 1
            
        st.success("✅ Ready to create a new template!")
        st.rerun()

with save_col3:
    st.write("")  # Empty space

# View all templates section
st.markdown("---")
st.markdown("### 📋 All Templates")

try:
    conn = sqlite3.connect('vidyanti.db')
    cursor = conn.cursor()
    cursor.execute("""SELECT id, name, source, category, status, created_at, content 
                     FROM templates WHERE user_id = ? ORDER BY created_at DESC""",
                  (st.session_state.user_data['id'],))
    templates_data = cursor.fetchall()
    conn.close()
    
    if templates_data:
        # Prepare data for interactive dataframe
        df = pd.DataFrame(templates_data, columns=['ID', 'Name', 'Source', 'Category', 'Status', 'Created', 'Content'])
        display_df = df.drop('Content', axis=1)  # Don't show content in table
        display_df['Created'] = pd.to_datetime(display_df['Created']).dt.strftime('%Y-%m-%d')
        
        # Interactive dataframe with single row selection
        st.markdown("**Select Template for Actions:**")
        event = st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            on_select="rerun",
            selection_mode="single-row",
            column_config={
                "ID": st.column_config.NumberColumn("ID", width="small"),
                "Name": st.column_config.TextColumn("Template Name", width="large"),
                "Source": st.column_config.TextColumn("Source", width="medium"),
                "Category": st.column_config.TextColumn("Category", width="small"),
                "Status": st.column_config.TextColumn("Status", width="small"),
                "Created": st.column_config.DateColumn("Created", width="medium")
            }
        )
        
        # Action buttons when a row is selected
        if event.selection.rows:
            selected_row_index = event.selection.rows[0]
            selected_template_data = templates_data[selected_row_index]
            
            st.markdown("---")
            action_col1, action_col2, action_col3 = st.columns([1, 1, 2])
            
            with action_col1:
                # Modify button
                if st.button("✏️ Modify Template", use_container_width=True, type="primary"):
                    # Load template data for editing
                    st.session_state.template_content = selected_template_data[6]  # content
                    st.session_state.loaded_template_name = selected_template_data[1]  # name
                    st.session_state.loaded_template_source = selected_template_data[2]  # source
                    st.session_state.loaded_template_category = selected_template_data[3]  # category
                    st.session_state.loaded_template_status = selected_template_data[4]  # status
                    st.session_state.editing_template_id = selected_template_data[0]  # Store template ID for updating
                    
                    # Force template editor refresh
                    if 'template_update_counter' in st.session_state:
                        st.session_state.template_update_counter += 1
                        
                    st.success(f"✅ Template '{selected_template_data[1]}' loaded for editing!")
                    st.rerun()
            
            with action_col2:
                # Delete button
                if st.button("🗑️ Delete Template", use_container_width=True, type="secondary"):
                    st.session_state.delete_template_id = selected_template_data[0]
                    st.session_state.delete_template_name = selected_template_data[1]
                    st.session_state.show_delete_confirmation = True
                    st.rerun()
            
            with action_col3:
                st.info(f"📝 Selected: **{selected_template_data[1]}**")
        
        # Delete confirmation dialog
        if st.session_state.get('show_delete_confirmation', False):
            st.markdown("---")
            st.warning(f"⚠️ **Delete Confirmation**")
            st.write(f"Are you sure you want to delete the template **'{st.session_state.delete_template_name}'**?")
            st.write("This action cannot be undone.")
            
            confirm_col1, confirm_col2, confirm_col3 = st.columns([1, 1, 2])
            
            with confirm_col1:
                if st.button("✅ Yes, Delete", type="primary", use_container_width=True):
                    try:
                        conn = sqlite3.connect('vidyanti.db')
                        cursor = conn.cursor()
                        cursor.execute("DELETE FROM templates WHERE id = ? AND user_id = ?", 
                                     (st.session_state.delete_template_id, st.session_state.user_data['id']))
                        conn.commit()
                        conn.close()
                        
                        st.success(f"✅ Template '{st.session_state.delete_template_name}' deleted successfully!")
                        
                        # Clear confirmation state
                        st.session_state.show_delete_confirmation = False
                        if 'delete_template_id' in st.session_state:
                            del st.session_state.delete_template_id
                        if 'delete_template_name' in st.session_state:
                            del st.session_state.delete_template_name
                        
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error deleting template: {str(e)}")
            
            with confirm_col2:
                if st.button("❌ Cancel", use_container_width=True):
                    # Clear confirmation state
                    st.session_state.show_delete_confirmation = False
                    if 'delete_template_id' in st.session_state:
                        del st.session_state.delete_template_id
                    if 'delete_template_name' in st.session_state:
                        del st.session_state.delete_template_name
                    st.rerun()
            
            with confirm_col3:
                st.write("")  # Empty space
    else:
        st.info("📭 No templates found. Create your first template above!")
        
except Exception as e:
    st.error(f"❌ Error fetching templates: {str(e)}")

# Quick Actions
st.markdown("---")
st.markdown("### ⚡ Quick Actions")
col1, col2, col3, col4 = st.columns(4)

with col1:
    if st.button("📝 Use Template in Editor", use_container_width=True):
        st.switch_page("pages/3_Question_Paper.py")

with col2:
    if st.button("📚 View Knowledge Base", use_container_width=True):
        st.switch_page("pages/1_Knowledge_Base.py")

with col3:
    if st.button("📊 Template Analytics", use_container_width=True):
        st.info("Coming soon: Template usage analytics")

with col4:
    if st.button("📤 Export Templates", use_container_width=True):
        st.info("Coming soon: Export templates as files")
