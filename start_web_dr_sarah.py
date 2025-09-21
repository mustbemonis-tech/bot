#!/usr/bin/env python3
"""
Web startup script for Dr. Sarah AI Mental Health Companion
Runs the enhanced Flask API with the improved model
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def main():
    """Start the web version of Dr. Sarah AI."""
    print("🌐 Starting Dr. Sarah AI - Web Interface")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not os.path.exists('src/backend/enhanced_api.py'):
        print("❌ Error: Please run this script from the project root directory")
        print("Expected to find: src/backend/enhanced_api.py")
        return
    
    # Set environment variables for production-like behavior
    os.environ['FLASK_ENV'] = 'production'
    os.environ['FLASK_DEBUG'] = '0'
    
    print("🚀 Initializing enhanced Dr. Sarah AI...")
    print("📊 Model: Microsoft Phi-3 Mini 4K Instruct")
    print("🔧 Features: Dynamic token budgeting, streaming, crisis detection")
    print("🌐 Interface: Modern web UI with voice support")
    print("-" * 50)
    
    try:
        # Get the project root directory
        project_root = Path(__file__).parent.absolute()
        
        # Start the enhanced API server from project root
        print("🤖 Starting Flask server with enhanced model...")
        print("📍 URL: http://localhost:5000")
        print("💡 Press Ctrl+C to stop the server")
        print("-" * 50)
        
        # Run the enhanced API server from project root
        enhanced_api_path = project_root / 'src' / 'backend' / 'enhanced_api.py'
        subprocess.run([sys.executable, str(enhanced_api_path)], cwd=str(project_root), check=True)
        
    except KeyboardInterrupt:
        print("\n\n👋 Dr. Sarah AI server stopped.")
        print("Take care, and remember mental health support is always available!")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error starting server: {e}")
        print("Please check the error messages above and try again.")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")

if __name__ == "__main__":
    main()
