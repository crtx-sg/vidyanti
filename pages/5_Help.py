import streamlit as st

import sys
sys.path.append('/home/sganesh/crtx/eduqp/vidyanti')
from common.navigation import render_compact_navigation

st.set_page_config(page_title="Help & Support - Vidyanti - AI assisted tool for Teachers", layout="wide", page_icon="❓")

# Authentication Check
if not st.session_state.get('authenticated'):
    st.error("🔒 Please log in to access this page.")
    if st.button("Go to Login"):
        st.switch_page("app.py")
    st.stop()

# Sidebar with compact navigation
with st.sidebar:
    # Add compact navigation
    render_compact_navigation()
    
    st.markdown("### ❓ Help & Support")
    st.markdown("Navigate through comprehensive help documentation and support resources.")
    
    st.markdown("---")
    
    st.markdown("**🔍 Quick Links:**")
    st.markdown("• Quick Start Guide")
    st.markdown("• Configuration Help")  
    st.markdown("• Troubleshooting")
    st.markdown("• Feature Documentation")

# Custom CSS for better styling
st.markdown("""
<style>
    .help-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
    }
    .help-section {
        background: white;
        border: 2px solid #e3f2fd;
        border-radius: 10px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.15);
    }
    .feature-card {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .quick-start {
        background: white;
        border-left: 4px solid #10b981;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0 8px 8px 0;
    }
    .troubleshooting {
        background: white;
        border-left: 4px solid #f59e0b;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0 8px 8px 0;
    }
    .warning-box {
        background: white;
        border-left: 4px solid #ef4444;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0 8px 8px 0;
    }
    
    /* Fix text visibility for specific content sections */
    .quick-start h2, .quick-start h3, .quick-start h4 {
        color: #065f46 !important;
    }
    .quick-start p, .quick-start li {
        color: #064e3b !important;
    }
    .troubleshooting h3, .troubleshooting h4 {
        color: #92400e !important;
    }
    .troubleshooting p, .troubleshooting li {
        color: #b45309 !important;
    }
    .warning-box h4 {
        color: #991b1b !important;
    }
    .warning-box p, .warning-box li {
        color: #7f1d1d !important;
    }
    
    /* General text visibility fixes */
    .help-section h3, .help-section h4 {
        color: #1a202c !important;
    }
    .help-section p, .help-section li, .help-section ul, .help-section ol {
        color: #2d3748 !important;
    }
    
    /* Fix feature-card step headings visibility */
    .feature-card h3, .feature-card h4 {
        color: #1a202c !important;
        font-weight: 600;
    }
    .feature-card p, .feature-card li, .feature-card ol {
        color: #2d3748 !important;
    }
</style>
""", unsafe_allow_html=True)

# Page header
st.markdown("""
<div class="help-header">
    <h1>❓ Help & Support Center</h1>
    <p>Complete guide to using Vidyanti - Question Paper Generator</p>
</div>
""", unsafe_allow_html=True)

# Navigation tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🚀 Quick Start", 
    "📋 User Guide", 
    "🔧 Configuration", 
    "🔍 Troubleshooting", 
    "📞 Support"
])

with tab1:
    st.markdown("""
    <div class="quick-start">
        <h2>🚀 Quick Start Guide</h2>
        <p>Get up and running with Vidyanti in minutes!</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <h3>📚 Step 1: Set Up Knowledge Base</h3>
            <ol>
                <li>Go to <strong>Knowledge Base</strong> from the sidebar</li>
                <li>Click <strong>"Add New Collection"</strong></li>
                <li>Upload your PDF textbooks and materials</li>
                <li>Wait for processing to complete</li>
                <li>Your content is now searchable!</li>
            </ol>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="feature-card">
            <h3>🤖 Step 3: Configure AI (Optional)</h3>
            <ol>
                <li>Go to <strong>Settings → LLM Configuration</strong></li>
                <li>Choose your AI provider (OpenAI, Claude, Gemini)</li>
                <li>Enter your API key securely</li>
                <li>Test the connection</li>
                <li>Save your configuration</li>
            </ol>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <h3>📝 Step 2: Create a Template</h3>
            <ol>
                <li>Navigate to <strong>Templates</strong></li>
                <li>Choose from pre-built templates or create custom</li>
                <li>Select appropriate category (Science, Math, etc.)</li>
                <li>Design your question paper layout</li>
                <li>Save template for future use</li>
            </ol>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="feature-card">
            <h3>✍️ Step 4: Generate Question Paper</h3>
            <ol>
                <li>Go to <strong>Question Paper Editor</strong></li>
                <li>Load a template or start from scratch</li>
                <li>Use AI Assistant for question generation</li>
                <li>Review and edit in live preview</li>
                <li>Save and download as PDF</li>
            </ol>
        </div>
        """, unsafe_allow_html=True)

with tab2:
    st.markdown("## 📋 Complete User Guide")
    
    guide_section = st.selectbox(
        "Select a section:",
        [
            "📚 Knowledge Base Management",
            "📝 Template System", 
            "✍️ Question Paper Editor",
            "🤖 AI Writing Assistant",
            "⚙️ Settings & Configuration",
            "📄 Export & Publishing"
        ]
    )
    
    if guide_section == "📚 Knowledge Base Management":
        st.markdown("### 📚 Knowledge Base Management")
        
        st.markdown("#### 🔵 Adding Content")
        st.markdown("""
        • **PDF Upload:** Upload textbooks, research papers, study materials
        • **Web Content:** Add relevant educational websites and online resources  
        • **Batch Processing:** Upload multiple files simultaneously
        • **Content Organization:** Create collections by subject or topic
        """)
        
        st.markdown("#### 🔵 Managing Collections")
        st.markdown("""
        • **Create Collections:** Organize content by subject, grade, or topic
        • **Add Metadata:** Include keywords, tags, and descriptions
        • **Search & Filter:** Find specific documents quickly
        • **Delete/Update:** Manage your content library
        """)
        
        st.markdown("#### 🔵 Content Processing")
        st.markdown("""
        • **Text Extraction:** Automatic text extraction from PDFs
        • **Image Processing:** Extract and catalog images from documents
        • **Indexing:** Create searchable indexes for fast retrieval
        • **Quality Check:** Review processing status and results
        """)
    
    elif guide_section == "📝 Template System":
        st.markdown("### 📝 Template System")
        
        st.markdown("#### 🔵 Using Pre-built Templates")
        st.markdown("""
        • **Science Templates:** Physics, Chemistry, Biology formats
        • **Mathematics:** Problem sets, equations, proofs
        • **Literature:** Essay questions, comprehension, analysis
        • **General Education:** Mixed format templates
        """)
        
        st.markdown("#### 🔵 Creating Custom Templates")
        st.markdown("""
        • **Layout Design:** Create professional question paper layouts
        • **Section Structure:** Define MCQ, short answer, essay sections
        • **Styling:** Apply fonts, spacing, and formatting
        • **Reusability:** Save for future question papers
        """)
        
        st.markdown("#### 🔵 Template Management")
        st.markdown("""
        • **Categories:** Organize templates by subject or type
        • **Version Control:** Maintain different versions
        • **Sharing:** Export templates for colleagues
        • **Import:** Use templates from other educators
        """)
    
    elif guide_section == "✍️ Question Paper Editor":
        st.markdown("### ✍️ Question Paper Editor")
        
        st.markdown("#### 🔵 Editor Interface")
        st.markdown("""
        • **Split View:** Editor on left, live preview on right
        • **Rich Text Editing:** Markdown support for formatting
        • **Toolbar:** Quick access to formatting tools
        • **Auto-Save:** Automatic saving every few minutes
        """)
        
        st.markdown("#### 🔵 Quick Insert Tools")
        st.markdown("""
        • **MCQ Template:** Multiple choice question format
        • **Short Answer:** Brief response questions
        • **Essay Questions:** Long-form answer format
        • **Tables:** Structured data presentation
        • **Answer Keys:** Solution sections
        """)
        
        st.markdown("#### 🔵 Formatting Options")
        st.markdown("""
        • **Typography:** Professional fonts and sizing
        • **Layout:** Margins, spacing, alignment
        • **Mathematical Notation:** Support for equations
        • **Images:** Insert diagrams and illustrations
        """)
    
    elif guide_section == "🤖 AI Writing Assistant":
        st.markdown("### 🤖 AI Writing Assistant")
        
        st.markdown("#### 🔵 Question Generation")
        st.markdown("""
        • **Context-Aware:** Generates questions from your knowledge base
        • **Multiple Types:** MCQs, short answers, essays, case studies
        • **Difficulty Levels:** Easy, medium, hard classifications
        • **Subject-Specific:** Tailored to your teaching materials
        """)
        
        st.markdown("#### 🔵 Content Suggestions")
        st.markdown("""
        • **Topic Analysis:** Identify important concepts from materials
        • **Question Improvement:** Suggestions for better wording
        • **Difficulty Balancing:** Ensure appropriate mix of question types
        • **Coverage Analysis:** Check topic completeness
        """)
        
        st.markdown("#### 🔵 Interactive Chat")
        st.markdown("""
        • **Natural Language:** Ask questions in plain English
        • **Context Search:** Find specific information in your materials
        • **Quick Queries:** Pre-built question generation buttons
        • **Iterative Refinement:** Improve generated content
        """)
    
    elif guide_section == "⚙️ Settings & Configuration":
        st.markdown("### ⚙️ Settings & Configuration")
        
        st.markdown("#### 🔵 LLM Configuration")
        st.markdown("""
        • **Provider Selection:** OpenAI, Anthropic Claude, Google Gemini
        • **API Keys:** Secure credential management
        • **Model Selection:** Choose specific AI models
        • **Connection Testing:** Verify setup before use
        """)
        
        st.markdown("#### 🔵 Knowledge Base Settings")
        st.markdown("""
        • **Processing Options:** Text extraction preferences
        • **Search Configuration:** Similarity thresholds and algorithms
        • **Chunk Size:** Text processing parameters
        • **Maximum Results:** Control search result quantity
        """)
        
        st.markdown("#### 🔵 User Preferences")
        st.markdown("""
        • **Editor Settings:** Fonts, themes, display options
        • **Default Values:** Set preferred templates and formats
        • **Notification Preferences:** Control alerts and updates
        • **Privacy Settings:** Data handling preferences
        """)
    
    elif guide_section == "📄 Export & Publishing":
        st.markdown("### 📄 Export & Publishing")
        
        st.markdown("#### 🔵 PDF Generation")
        st.markdown("""
        • **High-Quality Output:** Professional typesetting for printing
        • **Custom Styling:** Apply institutional branding
        • **Page Layout:** Margins, headers, footers, page numbers
        • **Font Optimization:** Print-ready typography
        """)
        
        st.markdown("#### 🔵 Export Options")
        st.markdown("""
        • **PDF Download:** Direct download of formatted question papers
        • **HTML Export:** Web-ready format for online platforms
        • **Template Export:** Share templates with colleagues
        • **Batch Export:** Generate multiple variants
        """)
        
        st.markdown("#### 🔵 Quality Control")
        st.markdown("""
        • **Preview:** Review formatting before export
        • **Print Preview:** See exactly how it will print
        • **Format Validation:** Check for formatting issues
        • **Error Detection:** Identify potential problems
        """)

with tab3:
    st.markdown("## 🔧 Configuration Guide")
    
    st.markdown("### 🤖 AI Provider Setup")
        
    st.markdown("#### 🔵 OpenAI Configuration")
    st.markdown("""
    1. Go to OpenAI Platform (https://platform.openai.com)
    2. Create account and navigate to API Keys
    3. Generate new API key
    4. In Vidyanti Settings → LLM Configuration:
        - Select "OpenAI" as provider
        - Enter API URL: `https://api.openai.com/v1`
        - Paste your API key
        - Click "Test Connection"
    """)
    
    st.markdown("#### 🔵 Anthropic Claude Configuration")
    st.markdown("""
    1. Visit Anthropic Console (https://console.anthropic.com)
    2. Create account and get API access
    3. Generate API key
    4. In Vidyanti Settings → LLM Configuration:
        - Select "Anthropic" as provider
        - Enter API URL: `https://api.anthropic.com/v1`
        - Paste your API key
        - Test the connection
    """)
    
    st.markdown("#### 🔵 Google Gemini Configuration")
    st.markdown("""
    1. Go to Google AI Studio (https://ai.google.dev)
    2. Create project and enable Gemini API
    3. Generate API key
    4. In Vidyanti Settings → LLM Configuration:
        - Select "Gemini" as provider
        - Enter API URL: `https://generativelanguage.googleapis.com/v1/models/gemini-pro:generateContent`
        - Paste your API key
        - Test the connection
    """)
    
    st.markdown("""
    <div class="warning-box">
        <h4>⚠️ API Key Security</h4>
        <ul>
            <li>Never share your API keys with others</li>
            <li>API keys are stored securely in your local database</li>
            <li>Regularly rotate your API keys for security</li>
            <li>Monitor your API usage on provider dashboards</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with tab4:
    st.markdown("## 🔍 Troubleshooting Guide")
    
    st.markdown("""
    <div class="troubleshooting">
        <h3>🔧 Common Issues & Solutions</h3>
    </div>
    """, unsafe_allow_html=True)
    
    issues = [
        {
            "title": "❌ Application Won't Start",
            "solutions": [
                "Ensure Python 3.8+ is installed and in PATH",
                "Check if port 8501 is available",
                "Try restarting your computer",
                "Run installer as Administrator (Windows)",
                "Check antivirus software blocking Streamlit"
            ]
        },
        {
            "title": "❌ PDF Generation Fails",
            "solutions": [
                "Install WeasyPrint: pip install weasyprint",
                "Check internet connection for font downloads",
                "Verify HTML content is valid",
                "Try smaller content for testing",
                "Check available disk space"
            ]
        },
        {
            "title": "❌ AI Features Not Working",
            "solutions": [
                "Verify API key is entered correctly",
                "Check API provider service status",
                "Ensure internet connection is stable",
                "Verify API key has sufficient credits",
                "Test connection in Settings"
            ]
        },
        {
            "title": "❌ Knowledge Base Issues",
            "solutions": [
                "Ensure PDF files are not password-protected",
                "Check PDF file size (under 100MB recommended)",
                "Verify PDF contains extractable text",
                "Wait for processing to complete",
                "Check available storage space"
            ]
        },
        {
            "title": "❌ Templates Not Loading",
            "solutions": [
                "Refresh the page and try again",
                "Check if template was saved properly",
                "Verify template content is valid",
                "Clear browser cache",
                "Create new template as backup"
            ]
        }
    ]
    
    for issue in issues:
        with st.expander(issue["title"]):
            st.markdown("**Solutions:**")
            for solution in issue["solutions"]:
                st.markdown(f"• {solution}")
    
    st.markdown("""
    <div class="help-section">
        <h3>🔍 System Requirements</h3>
        <ul>
            <li><strong>Operating System:</strong> Windows 10/11, macOS 10.14+, Linux (Ubuntu 18.04+)</li>
            <li><strong>Python:</strong> Version 3.8 or higher</li>
            <li><strong>RAM:</strong> Minimum 4GB (8GB recommended)</li>
            <li><strong>Storage:</strong> 2GB free space for application and data</li>
            <li><strong>Internet:</strong> Required for AI features and initial setup</li>
            <li><strong>Browser:</strong> Chrome, Firefox, Safari, or Edge (latest versions)</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with tab5:
    st.markdown("## 📞 Support & Contact")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="help-section">
            <h3>📧 Getting Help</h3>
            
            <h4>🔵 Before Contacting Support</h4>
            <ol>
                <li>Check this help documentation</li>
                <li>Review error messages carefully</li>
                <li>Try the troubleshooting solutions</li>
                <li>Restart the application</li>
                <li>Check system requirements</li>
            </ol>
            
            <h4>🔵 Information to Include</h4>
            <ul>
                <li>Operating system and version</li>
                <li>Python version</li>
                <li>Error messages (exact text)</li>
                <li>Steps to reproduce the issue</li>
                <li>Screenshots if relevant</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="help-section">
            <h3>🌟 Feature Requests</h3>
            
            <h4>🔵 Suggest Improvements</h4>
            <p>We welcome suggestions for new features and improvements!</p>
            
            <h4>🔵 Coming Soon</h4>
            <ul>
                <li>Collaborative editing</li>
                <li>Question bank management</li>
                <li>Advanced analytics</li>
                <li>Mobile app support</li>
                <li>Integration with LMS platforms</li>
            </ul>
            
            <h4>🔵 Community</h4>
            <p>Connect with other educators using Vidyanti:</p>
            <ul>
                <li>Share templates and best practices</li>
                <li>Get tips from experienced users</li>
                <li>Participate in feature discussions</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="quick-start">
        <h3>💡 Pro Tips for Better Results</h3>
        <ul>
            <li><strong>Organize Content:</strong> Use clear naming for collections and templates</li>
            <li><strong>Regular Backups:</strong> Export important templates regularly</li>
            <li><strong>Quality PDFs:</strong> Use high-quality, text-based PDFs for best extraction</li>
            <li><strong>Descriptive Keywords:</strong> Add relevant tags to your knowledge base</li>
            <li><strong>Test AI Settings:</strong> Experiment with different prompts and parameters</li>
            <li><strong>Template Consistency:</strong> Develop standard formats for your institution</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 1rem;">
    <p><strong>🧠 Vidyanti - Question Paper Generator</strong></p>
    <p>Making quality education accessible through intelligent question paper creation</p>
    <p>Version 2.0 | Built for Educators</p>
</div>
""", unsafe_allow_html=True)