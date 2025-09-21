#!/usr/bin/env python3
"""
Development startup script for Dr. Sarah AI Mental Health Companion
Runs the enhanced Flask API with debug mode enabled for development
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def main():
    """Start the web version of Dr. Sarah AI in development mode."""
    print("🌐 Starting Dr. Sarah AI - Web Interface (Development Mode)")
    print("=" * 60)
    
    # Check if we're in the right directory
    if not os.path.exists('src/backend/enhanced_api.py'):
        print("❌ Error: Please run this script from the project root directory")
        print("Expected to find: src/backend/enhanced_api.py")
        return
    
    # Set environment variables for development
    os.environ['FLASK_ENV'] = 'development'
    os.environ['FLASK_DEBUG'] = '1'
    
    print("🚀 Initializing enhanced Dr. Sarah AI (Development Mode)...")
    print("📊 Model: Microsoft Phi-3 Mini 4K Instruct")
    print("🔧 Features: Dynamic token budgeting, streaming, crisis detection")
    print("🌐 Interface: Modern web UI with voice support")
    print("⚠️  DEBUG MODE: Auto-reload enabled, model will reload on file changes")
    print("-" * 60)
    
    try:
        # Get the project root directory
        project_root = Path(__file__).parent.absolute()
        
        # Start the enhanced API server from project root
        print("🤖 Starting Flask server with enhanced model...")
        print("📍 URL: http://localhost:5000")
        print("💡 Press Ctrl+C to stop the server")
        print("-" * 60)
        
        # Run the enhanced API server from project root with debug mode
        enhanced_api_path = project_root / 'src' / 'backend' / 'enhanced_api.py'
        
        # Temporarily enable debug mode for development
        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            # Read the original file and modify debug setting
            with open(enhanced_api_path, 'r') as original:
                content = original.read()
                content = content.replace('debug=False', 'debug=True')
                f.write(content)
            temp_file = f.name
        
        try:
            subprocess.run([sys.executable, temp_file], cwd=str(project_root), check=True)
        finally:
            # Clean up temp file
            os.unlink(temp_file)
        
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
