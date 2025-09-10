import streamlit as st

def render_compact_navigation():
    """Common compact navigation component for pages with sidebars"""
    
    # Enhanced CSS to hide default navigation and remove white boxes
    st.markdown("""
    <style>
    /* Hide Streamlit's default navigation links */
    .css-1d391kg, .css-1v0mbdj, [data-testid="stSidebarNav"] {
        display: none !important;
    }
    /* Remove white containers around navigation */
    .compact-nav .element-container {
        background: none !important;
        border: none !important;
        box-shadow: none !important;
    }
    /* Enhanced compact navigation styling */
    .compact-nav {
        background: linear-gradient(135deg, #f8f9ff 0%, #ffffff 100%) !important;
        border: 1px solid #e3f2fd !important;
        border-radius: 8px !important;
        padding: 0.8rem !important;
        margin-bottom: 1rem !important;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05) !important;
    }
    .compact-nav .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 6px !important;
        font-size: 0.8rem !important;
        padding: 0.4rem 0.6rem !important;
        margin: 0.1rem !important;
        height: 2rem !important;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1) !important;
    }
    .compact-nav .stButton > button:hover {
        background: linear-gradient(135deg, #5a6fd8 0%, #6a4190 100%) !important;
        transform: translateY(-1px) !important;
        box-shadow: 0 2px 6px rgba(0,0,0,0.15) !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Add compact navigation at the top of sidebar
    st.markdown('<div class="compact-nav">', unsafe_allow_html=True)
    st.markdown("**🧭 Navigate**")
    
    nav_col1, nav_col2 = st.columns(2)
    
    with nav_col1:
        if st.button("📚 KB", use_container_width=True, key="nav_kb", help="Knowledge Base"):
            st.switch_page("pages/1_Knowledge_Base.py")
        if st.button("✍️ QP", use_container_width=True, key="nav_qp", help="Question Paper Editor"):
            st.switch_page("pages/3_Question_Paper.py")
    
    with nav_col2:
        if st.button("📝 Tpl", use_container_width=True, key="nav_tpl", help="Templates"):
            st.switch_page("pages/2_Templates.py")
        if st.button("⚙️ Set", use_container_width=True, key="nav_set", help="Settings"):
            st.switch_page("pages/4_Settings.py")
    
    # Additional navigation
    nav_col3, nav_col4 = st.columns(2)
    with nav_col3:
        if st.button("❓ Help", use_container_width=True, key="nav_help", help="Help & Support"):
            st.switch_page("pages/5_Help.py")
    with nav_col4:
        if st.button("🚪 Logout", use_container_width=True, key="nav_logout"):
            st.session_state.authenticated = False
            st.session_state.user_data = {}
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown("---")