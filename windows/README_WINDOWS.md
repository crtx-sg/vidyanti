# 🧠 Vidyanti - Windows Installation Guide

**AI assisted tool for Teachers**

## 🚀 Quick Installation (Recommended)

### Option 1: Simple One-Click Installer

**Perfect for teachers and non-technical users:**

1. **Prerequisites:**
   - Download the complete Vidyanti folder to your computer
   - Install Python 3.8+ from https://www.python.org/downloads/
   - ⚠️ **CRITICAL:** Check "Add Python to PATH" during Python installation

2. **Install Vidyanti:**
   - Double-click `Vidyanti_Installer.bat`
   - The installer will automatically:
     - Create a virtual environment
     - Install all required packages
     - Set up PDF generation support
     - Initialize the database
     - Create startup scripts
   - Installation takes 5-15 minutes depending on internet speed

3. **Launch Vidyanti:**
   - Double-click `Start_Vidyanti.bat` (or use desktop shortcut)
   - Vidyanti opens automatically in your web browser
   - Create your teacher account on first launch

---

## 🔧 Advanced Installation Options

### Option 2: Build Standalone Executable

For users who want a completely standalone application:

```batch
# Install PyInstaller
pip install pyinstaller

# Build executable
python build_executable.py
```

The executable will be created in the `dist/Vidyanti/` folder.

### Option 3: Manual Installation

For developers or advanced users:

```batch
# Create virtual environment
python -m venv vidyanti_env
vidyanti_env\Scripts\activate.bat

# Install dependencies
pip install -r requirements.txt

# Initialize database
python database.py

# Run application
streamlit run app.py
```

---

## 📋 System Requirements

- **Operating System:** Windows 10/11 (64-bit recommended)
- **Python:** 3.8 or higher
- **RAM:** Minimum 4GB (8GB recommended)
- **Storage:** 2GB free space
- **Internet:** Required for AI features and initial setup

---

## ✨ Complete Feature Set

### 🔐 **Secure User System**
- Personal teacher accounts with secure authentication
- Private workspace for your content and settings
- User-specific templates and knowledge base

### 📚 **Advanced Knowledge Base**
- **PDF Upload & Processing:** Import textbooks, study materials, research papers
- **Web Content Integration:** Add relevant websites and online resources
- **Intelligent Search:** Find specific information across all your materials
- **Image & Text Extraction:** Automatic processing of PDF content with images
- **Collection Management:** Organize content by subject, grade, or topic

### 📝 **Professional Template System**  
- **Pre-built Templates:** Ready-to-use formats for different subjects
- **Custom Template Creation:** Design your own question paper layouts
- **Template Categories:** Science, Math, Literature, General Education
- **Reusable Components:** Save time with standardized formats

### ✍️ **Rich Question Paper Editor**
- **Live HTML Preview:** See exactly how your paper will look while typing
- **Markdown Editor:** Simple formatting without complex tools
- **Quick Insert Tools:** Add MCQs, short questions, essays with one click
- **Smart Templates:** Insert tables, answer spaces, sections automatically
- **Font Customization:** Choose fonts and sizes for professional appearance
- **Real-time Sync:** Changes appear instantly in preview

### 🤖 **AI Writing Assistant**
- **Intelligent Question Generation:** Create questions from your knowledge base
- **Multiple Question Types:** MCQs, short answers, essays, case studies
- **Difficulty Assessment:** Balance easy, medium, and hard questions
- **Content Suggestions:** Get ideas for improving question quality
- **Context-Aware:** AI understands your uploaded materials

### 📄 **Professional Export Options**
- **Direct PDF Generation:** Download properly formatted PDF question papers
- **HTML Export:** Web-ready format for online distribution
- **Print Optimization:** Perfect formatting for physical printing
- **Custom Styling:** Apply your institution's branding and formatting

### ⚙️ **Comprehensive Settings**
- **LLM Integration:** Configure OpenAI, Anthropic Claude, or Google Gemini
- **Editor Preferences:** Customize themes, fonts, and display options
- **Knowledge Base Configuration:** Fine-tune search and processing settings
- **User Profile Management:** Update personal information and preferences

---

## 🚦 Getting Started

1. **First Time Setup:**
   - Run the installer
   - Start Vidyanti
   - Create your account
   - Configure settings (optional)

2. **Creating Your First Question Paper:**
   - Go to "Templates" to create a template (optional)
   - Navigate to "Question Paper Editor"
   - Use the markdown editor to write your questions
   - Preview your work in real-time
   - Save and download as PDF

3. **Building Knowledge Base:**
   - Go to "Knowledge Base"
   - Upload PDF files
   - Use the knowledge to help generate contextual questions

---

## 🔧 Troubleshooting

### Common Issues:

**❌ Python not found:**
- Install Python from python.org
- Make sure to check "Add Python to PATH"

**❌ Installation fails:**
- Run Command Prompt as Administrator
- Try: `pip install --user -r requirements.txt`

**❌ Application won't start:**
- Check if port 8501 is available
- Try restarting your computer
- Check antivirus software (may block Streamlit)

**❌ Browser doesn't open:**
- Manually open: http://localhost:8501
- Try a different browser

### Getting Help:

- Check the console window for error messages
- Ensure all files are in the same folder
- Try running `python launcher.py` manually

---

## 📁 File Structure

```
Vidyanti/
├── app.py                 # Main application
├── launcher.py           # Windows launcher
├── auth.py               # Authentication system
├── database.py           # Database setup
├── kb_utils.py          # Knowledge base utilities
├── requirements.txt      # Python dependencies
├── Vidyanti_Installer.bat # Windows installer
├── Start_Vidyanti.bat    # Startup script (created by installer)
├── pages/               # Application pages
│   ├── 1_Knowledge_Base.py
│   ├── 2_Templates.py
│   ├── 3_Question_Paper.py
│   └── 4_Settings.py
└── vidyanti_env/         # Virtual environment (created by installer)
```

---

## 🔄 Updates

To update Vidyanti:
1. Download the new version
2. Replace old files with new ones
3. Run the installer again
4. Your data and settings will be preserved

---

## 🗑️ Uninstallation

To completely remove Vidyanti:
1. Delete the Vidyanti folder
2. That's it! (No registry entries or system files to clean)

---

## 🎓 For Teachers

Vidyanti is designed specifically for educators:

- **Simple Interface:** No technical knowledge required
- **Offline Capable:** Works without internet (except AI features)
- **Professional Output:** Generate publication-ready question papers
- **Template System:** Reuse formats for consistent papers
- **Knowledge Integration:** Use your teaching materials to generate questions

---

## 📞 Support

For technical support or feature requests:
- Check the troubleshooting section above
- Review error messages in the console window
- Ensure Python and all dependencies are properly installed