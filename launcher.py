#!/usr/bin/env python3
"""
Vidyanti - Question Paper Generator Launcher
This script launches the Streamlit application.
"""

import os
import sys
import subprocess
import webbrowser
import time
import threading
from pathlib import Path

def find_free_port(start_port=8501):
    """Find a free port starting from start_port"""
    import socket
    for port in range(start_port, start_port + 100):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(('localhost', port))
                return port
        except OSError:
            continue
    return start_port

def open_browser(url):
    """Open browser after a delay"""
    time.sleep(3)
    webbrowser.open(url)

def main():
    # Get the directory where the script is located
    script_dir = Path(__file__).parent.absolute()
    os.chdir(script_dir)
    
    # Find a free port
    port = find_free_port()
    
    # Construct the URL
    url = f"http://localhost:{port}"
    
    print("=" * 60)
    print("🧠 Vidyanti - Question Paper Generator")
    print("=" * 60)
    print(f"Starting application on: {url}")
    print("The application will open in your default browser...")
    print("To stop the application, close this window or press Ctrl+C")
    print("=" * 60)
    
    # Start browser opener in a separate thread
    browser_thread = threading.Thread(target=open_browser, args=(url,))
    browser_thread.daemon = True
    browser_thread.start()
    
    try:
        # Launch Streamlit
        cmd = [
            sys.executable, '-m', 'streamlit', 'run', 'app.py',
            '--server.port', str(port),
            '--server.headless', 'true',
            '--server.fileWatcherType', 'none',
            '--browser.gatherUsageStats', 'false'
        ]
        subprocess.run(cmd, check=True)
    except KeyboardInterrupt:
        print("\n\nApplication stopped by user.")
    except Exception as e:
        print(f"\nError starting application: {e}")
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()