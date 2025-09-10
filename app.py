import streamlit as st
from auth import register_user, login_user
from database import initialize_database

st.set_page_config(
    page_title="Vidyanti - AI assisted tool for Teachers", 
    layout="wide",
    page_icon="🧠",
    initial_sidebar_state="collapsed"
)

# Initialize database
try:
    initialize_database()
except:
    pass

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1rem 0;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .welcome-text {
        font-size: 1.2rem;
        text-align: center;
        margin: 2rem 0;
        color: #666;
    }
    .feature-card {
        padding: 1.5rem;
        border-radius: 10px;
        border: 2px solid #667eea;
        margin: 1rem 0;
        background: linear-gradient(135deg, #f8f9ff 0%, #ffffff 100%);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.15);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .feature-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.25);
    }
    .feature-card h3 {
        color: #4a5568 !important;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }
    .feature-card p {
        color: #2d3748 !important;
        line-height: 1.6;
        font-size: 0.95rem;
    }
    .stButton > button {
        width: 100%;
        border-radius: 5px;
        margin: 0.5rem 0;
    }
    .sidebar-nav {
        padding: 1.5rem;
        background: linear-gradient(135deg, #f8f9ff 0%, #ffffff 100%);
        border: 2px solid #e3f2fd;
        border-radius: 15px;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.1);
    }
    .sidebar-nav h3 {
        color: #667eea !important;
        font-weight: 700;
        font-size: 1.1rem;
        margin-bottom: 1rem;
        text-align: center;
        border-bottom: 2px solid #e3f2fd;
        padding-bottom: 0.5rem;
    }
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 10px;
        font-weight: 500;
        padding: 0.6rem 1rem;
        margin: 0.3rem 0;
        transition: all 0.3s ease;
        box-shadow: 0 2px 8px rgba(102, 126, 234, 0.2);
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #5a6fd8 0%, #6a4190 100%);
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    }
    .logout-button {
        background: linear-gradient(135deg, #f56565 0%, #e53e3e 100%) !important;
    }
    .logout-button:hover {
        background: linear-gradient(135deg, #e53e3e 0%, #c53030 100%) !important;
    }
</style>
""", unsafe_allow_html=True)

# --- Initialize Session State ---
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'user_data' not in st.session_state:
    st.session_state.user_data = {}

if st.session_state.authenticated:
    # Main application interface
    st.markdown(f"""
    <div class="main-header">
        <h1>🧠 Vidyanti - Question Paper Generator</h1>
        <p>Welcome back, {st.session_state.user_data.get('username', '')}!</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar navigation
    with st.sidebar:
        st.markdown('<div class="sidebar-nav">', unsafe_allow_html=True)
        st.markdown("### 📋 Navigation")
        if st.button("📚 Knowledge Base", width='stretch'):
            st.switch_page("pages/1_Knowledge_Base.py")
        if st.button("📝 Templates", width='stretch'):
            st.switch_page("pages/2_Templates.py")
        if st.button("✍️ Question Paper Editor", width='stretch'):
            st.switch_page("pages/3_Question_Paper.py")
        if st.button("⚙️ Settings", width='stretch'):
            st.switch_page("pages/4_Settings.py")
        if st.button("❓ Help & Support", width='stretch'):
            st.switch_page("pages/5_Help.py")
        
        st.markdown("---")
        st.markdown('<div class="logout-button">', unsafe_allow_html=True)
        if st.button("🚪 Logout", width='stretch', key="logout_btn"):
            st.session_state.authenticated = False
            st.session_state.user_data = {}
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Main dashboard content
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <h3>📚 Knowledge Base</h3>
            <p><strong>Upload PDFs, add web content, and build your knowledge repository</strong> for generating contextual questions from your educational materials.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <h3>📝 Templates</h3>
            <p><strong>Create and manage reusable templates</strong> for different types of question papers and presentations with pre-built formats.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="feature-card">
            <h3>✍️ Question Papers</h3>
            <p><strong>Generate professional question papers</strong> with live HTML preview, markdown editor, and knowledge base integration.</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="welcome-text">
        <p>Select a module from the sidebar to get started with creating your question papers!</p>
    </div>
    """, unsafe_allow_html=True)
    
else:
    # Login/Register interface
    st.markdown("""
    <div class="main-header">
        <h1>🧠 Vidyanti - Question Paper Generator</h1>
        <p>Your AI-powered assistant for creating intelligent question papers</p>
    </div>
    """, unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["🔑 Login", "📝 Register"])
    
    with tab1:
        st.markdown("### Welcome back!")
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            login_btn = st.form_submit_button("Login", width='stretch')
            
            if login_btn:
                if username and password:
                    success, result = login_user(username, password)
                    if success:
                        st.session_state.authenticated = True
                        st.session_state.user_data = result
                        st.success("Login successful!")
                        st.rerun()
                    else:
                        st.error(result)
                else:
                    st.warning("Please fill in all fields")
    
    with tab2:
        st.markdown("### Create your account")
        with st.form("register_form"):
            new_username = st.text_input("Username", placeholder="Choose a username")
            email = st.text_input("Email", placeholder="Enter your email")
            new_password = st.text_input("Password", type="password", placeholder="Create a password")
            confirm_password = st.text_input("Confirm Password", type="password", placeholder="Confirm your password")
            register_btn = st.form_submit_button("Register", width='stretch')
            
            if register_btn:
                if new_username and email and new_password and confirm_password:
                    if new_password == confirm_password:
                        success, result = register_user(new_username, email, new_password)
                        if success:
                            st.success("Registration successful! Please login.")
                        else:
                            st.error(result)
                    else:
                        st.error("Passwords do not match")
                else:
                    st.warning("Please fill in all fields")
