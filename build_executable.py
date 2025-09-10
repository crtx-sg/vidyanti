#!/usr/bin/env python3
"""
Build script for creating Windows executable of Vidyanti
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def create_spec_file():
    """Create PyInstaller spec file"""
    spec_content = '''
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

# Data files to include
datas = [
    ('pages', 'pages'),
    ('requirements.txt', '.'),
    ('README.md', '.'),
]

# Hidden imports for Streamlit and dependencies
hiddenimports = [
    'streamlit',
    'streamlit.web.cli',
    'streamlit_quill',
    'bcrypt',
    'sqlite3',
    'pypdf',
    'sentence_transformers',
    'chromadb',
    'markdown',
    'pandas',
    'yaml',
    'html2text',
    'auth',
    'database',
    'kb_utils',
    'click',
    'altair',
    'pillow',
    'numpy',
    'pyarrow',
    'tornado',
    'watchdog',
    'validators',
    'packaging',
    'importlib_metadata',
]

a = Analysis(
    ['launcher.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Vidyanti',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico'  # Add icon if available
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='Vidyanti'
)
'''
    
    with open('vidyanti.spec', 'w') as f:
        f.write(spec_content.strip())

def build_executable():
    """Build the executable using PyInstaller"""
    print("🔨 Building Vidyanti Windows Executable...")
    print("=" * 50)
    
    # Check if PyInstaller is installed
    try:
        import PyInstaller
        print(f"✅ PyInstaller found: {PyInstaller.__version__}")
    except ImportError:
        print("❌ PyInstaller not found. Installing...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'pyinstaller'])
    
    # Create spec file
    print("📝 Creating PyInstaller spec file...")
    create_spec_file()
    
    # Build executable
    print("🏗️  Building executable (this may take several minutes)...")
    try:
        cmd = [sys.executable, '-m', 'PyInstaller', 'vidyanti.spec', '--clean']
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ Build completed successfully!")
        
        # Copy additional files to dist folder
        dist_path = Path('dist/Vidyanti')
        if dist_path.exists():
            print("📁 Copying additional files...")
            
            # Copy app.py and other Python files
            for py_file in ['app.py', 'auth.py', 'database.py', 'kb_utils.py']:
                if Path(py_file).exists():
                    shutil.copy2(py_file, dist_path)
            
            # Copy pages directory
            if Path('pages').exists():
                shutil.copytree('pages', dist_path / 'pages', dirs_exist_ok=True)
            
            print("✅ Additional files copied!")
            print(f"📦 Executable created at: {dist_path.absolute()}")
            print(f"🚀 Run Vidyanti.exe to start the application")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Build failed: {e}")
        print("Error output:", e.stderr if e.stderr else "No error output")
        return False
    
    return True

if __name__ == "__main__":
    if build_executable():
        print("\n🎉 Build completed successfully!")
        print("The executable is located in the 'dist/Vidyanti' folder")
    else:
        print("\n💥 Build failed!")
        sys.exit(1)