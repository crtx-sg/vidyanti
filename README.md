# 🧠 Vidyanti

**The Complete AI-Powered Question Paper Generation Platform for Educators**

## 📚 What is Vidyanti?

Vidyanti is a comprehensive, professional-grade application designed specifically for teachers and educational institutions. It combines intelligent content management, AI-powered question generation, and professional publishing tools to revolutionize how educators create question papers, assessments, and educational content.

Whether you're preparing exams for a single class or managing assessments across an entire institution, Vidyanti streamlines your workflow while maintaining the highest standards of educational quality.

## ✨ Complete Feature Overview

### 🔐 **Enterprise-Grade User Management**
- **Secure Authentication**: Personal teacher accounts with encrypted password storage
- **Private Workspaces**: Each user gets their own secure content area
- **Session Management**: Automatic logout and session security
- **Multi-User Support**: Perfect for schools and educational institutions

### 📚 **Advanced Knowledge Base System**
- **PDF Processing**: Upload textbooks, research papers, study guides with automatic text extraction
- **Image Recognition**: Extract and process images from PDF documents
- **Web Integration**: Import content from educational websites and online resources
- **Smart Collections**: Organize content by subject, grade level, or topic
- **Intelligent Search**: Find specific information across all your educational materials
- **Context Awareness**: AI understands your uploaded content for better question generation

### 📝 **Professional Template Management**
- **Pre-Built Templates**: Ready-to-use formats for Science, Mathematics, Literature, and General Education
- **Custom Template Creation**: Design your own layouts and save them for reuse
- **Template Categories**: Organize templates by subject, difficulty, or format type
- **Institutional Branding**: Customize templates with your school's formatting standards
- **Import/Export**: Share templates with colleagues or across campuses

### ✍️ **Rich Question Paper Editor**
- **Live Preview**: See exactly how your question paper will look while you type
- **Professional Formatting**: Rich text editor with markdown support for mathematical expressions
- **Quick Insert Tools**: One-click insertion of MCQs, short answers, essays, tables, and diagrams
- **Smart Templates**: Pre-configured question formats that maintain consistent styling
- **Font Customization**: Professional typography options for print-ready documents
- **Real-Time Sync**: Changes appear instantly in the preview pane
- **Auto-Save**: Never lose your work with automatic saving

### 🤖 **AI-Powered Writing Assistant**
- **Intelligent Question Generation**: Create contextually relevant questions from your knowledge base
- **Multiple Question Types**: Generate MCQs, short answers, long essays, case studies, and more
- **Difficulty Balancing**: Automatically assess and balance question difficulty levels
- **Content Analysis**: AI analyzes your materials to suggest the most important topics
- **Personalized Suggestions**: Get recommendations based on your teaching style and subjects
- **Chat Interface**: Natural language interaction with your educational content

### 📄 **Professional Publishing & Export**
- **Direct PDF Generation**: Download publication-ready PDF question papers
- **High-Quality Formatting**: Professional typesetting suitable for official examinations
- **Custom Styling**: Apply your institution's branding and formatting guidelines
- **Print Optimization**: Perfect formatting for both digital and physical distribution
- **Batch Export**: Generate multiple question paper variants simultaneously
- **HTML Export**: Web-ready formats for online assessment platforms

### ⚙️ **Comprehensive Configuration System**
- **LLM Integration**: Support for OpenAI GPT, Anthropic Claude, Google Gemini, and more
- **API Configuration**: Easy setup for AI services with secure key management
- **Editor Preferences**: Customize themes, fonts, display options, and workspace layout
- **Knowledge Base Settings**: Fine-tune search algorithms, similarity thresholds, and processing options
- **User Profile Management**: Update personal information, preferences, and account settings
- **System Administration**: Manage categories, sources, and institutional preferences

## 🚀 Installation & Setup

### 🖥️ **Windows Installation (Recommended)**

**For Teachers and Non-Technical Users:**
1. Download the complete Vidyanti folder
2. Install Python 3.8+ from https://python.org (⚠️ Check "Add Python to PATH")
3. Double-click `windows/Vidyanti_Installer.bat`
4. Launch with `Start_Vidyanti.bat`

The Windows installer automatically handles:
- Virtual environment creation
- Package installation (including PDF support)
- Database initialization  
- Desktop shortcuts
- Startup scripts

### 🐧 **Linux/Mac Installation**

**Manual Installation:**
```bash
# Clone or download Vidyanti
git clone <repository-url> vidyanti
cd vidyanti

# Create virtual environment (recommended)
python3 -m venv vidyanti_env
source vidyanti_env/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Initialize database
python database.py

# Launch application
streamlit run app.py
```

### 🐳 **Docker Installation** (Coming Soon)

```bash
# Docker support for containerized deployment
docker build -t vidyanti .
docker run -p 8501:8501 vidyanti
```

### Step 2: Create Your Account
1. Open the application in your web browser
2. Click on the "Register" tab
3. Fill in your details (username, email, password)
4. Click "Register" to create your account

### Step 3: Build Your Knowledge Base
1. Go to "Knowledge Base" from the sidebar
2. Upload your PDF textbooks and materials
3. Add relevant website URLs
4. Organize content in named collections

### Step 4: Configure AI Services (Optional)
1. Go to "Settings" in the application
2. Navigate to "LLM Configuration"  
3. Choose your AI provider:
   - **OpenAI GPT**: Add your OpenAI API key
   - **Anthropic Claude**: Configure Claude API access
   - **Google Gemini**: Set up Gemini API credentials
4. Test the connection to ensure proper setup

### Step 5: Create Your First Question Paper
1. Navigate to "Question Paper Editor"
2. Choose from professional templates or start from scratch
3. Use the live preview to see formatting in real-time
4. Leverage AI assistance for question generation
5. Save, manage versions, and download as PDF

## ⚙️ Configuration & Customization

### 🤖 **AI Integration Setup**

**Supported AI Providers:**
- **OpenAI GPT Models**: GPT-3.5-turbo, GPT-4, GPT-4-turbo
- **Anthropic Claude**: Claude-3-5-sonnet, Claude-3-opus  
- **Google Gemini**: Gemini-pro, Gemini-pro-vision

**Configuration Steps:**
1. Obtain API keys from your chosen provider(s)
2. Navigate to Settings → LLM Configuration
3. Enter your API credentials securely
4. Test connection and save settings

### 📚 **Knowledge Base Configuration**

**Customize Search & Processing:**
- **Embedding Model**: Choose text embedding algorithms
- **Chunk Size**: Optimize text processing (default: 1000 characters)
- **Similarity Threshold**: Fine-tune search sensitivity (default: 0.7)
- **Maximum Results**: Control search result quantity (default: 5)

### 🎨 **Editor Preferences**

**Personalize Your Workspace:**
- **Font Selection**: Choose from professional fonts (Arial, Times New Roman, etc.)
- **Font Size**: Customize for comfortable reading (10-18px)
- **Editor Theme**: Select from multiple color schemes
- **Page Layout**: Configure preview options and line numbering

### 🏫 **Institutional Settings**

**For Schools and Organizations:**
- **Category Management**: Define custom subject categories
- **Template Standards**: Set institutional formatting requirements
- **User Management**: Control access and permissions
- **Branding**: Apply school logos and styling

## 📖 Markdown Quick Guide

### Basic Formatting:
```markdown
# Main Heading
## Sub Heading
**Bold text**
*Italic text*

- Bullet point
- Another point

1. Numbered list
2. Second item
```

### Question Paper Formatting:
```markdown
## Section A: Multiple Choice (20 marks)

**Q1.** What is the capital of France?
- a) London
- b) Berlin
- c) Paris ✓
- d) Madrid

## Section B: Short Answer (30 marks)

**Q1. (5 marks)** Explain photosynthesis.

**Answer Space:**
_________________________________
```

## 🛠️ Technical Requirements

- Python 3.8+
- Streamlit
- SQLite (included)
- Modern web browser

## 📁 File Structure

```
smartqp/
├── app.py                 # Main application
├── auth.py               # Authentication system
├── database.py           # Database setup
├── kb_utils.py           # Knowledge base utilities
├── requirements.txt      # Python dependencies
├── pages/
│   ├── 1_Knowledge_Base.py
│   ├── 2_Templates.py
│   ├── 3_Question_Paper.py
│   └── 4_Settings.py
└── smartqp.db           # Database file (created automatically)
```

## 🆘 Support & Tips

### Common Tasks:

**Creating MCQs:**
1. Use the "Add MCQ" button in the sidebar
2. Replace [X] with question numbers
3. Mark correct answers with ✓

**Adding Images:**
```markdown
![Image Description](image-url-or-path)
```

**Creating Tables:**
```markdown
| Column 1 | Column 2 | Column 3 |
|----------|----------|----------|
| Data     | Data     | Data     |
```

**Answer Spaces:**
```markdown
**Answer:**
_________________________________
_________________________________
```

### Troubleshooting:

**Can't see live preview?**
- Check your markdown syntax
- Use the help guide in the sidebar

**Template not loading?**
- Make sure you've saved the template first
- Check the Templates page

**Knowledge base not working?**
- Ensure PDFs are properly uploaded
- Check file format (PDF only for now)

## 🔮 Coming Soon

- AI-powered question generation
- Automatic difficulty assessment
- Bulk question import/export
- Collaborative editing
- Mobile app support

## 📞 Need Help?

If you encounter any issues:
1. Check this README first
2. Look at the built-in help guides
3. Contact your IT administrator
4. Report issues on the project repository

---

**Happy Teaching! 📚✨**

*Vidyanti - Making question paper creation simple and intelligent*
