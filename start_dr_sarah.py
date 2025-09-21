#!/usr/bin/env python3
"""
Clean startup script for Dr. Sarah AI Mental Health Companion
Handles warnings and provides a better user experience
"""

import os
import sys
import warnings

# Suppress all warnings for cleaner output
warnings.filterwarnings("ignore")

# Set environment variables to reduce warnings
os.environ['TOKENIZERS_PARALLELISM'] = 'false'
os.environ['HF_HUB_DISABLE_SYMLINKS_WARNING'] = '1'

def main():
    """Clean startup for Dr. Sarah AI."""
    print("🧠 Dr. Sarah AI - Mental Health Companion")
    print("=" * 50)
    print("🚀 Starting up... (This may take a moment)")
    print("💡 Any warnings during model loading are normal")
    print("=" * 50)
    
    try:
        # Import and run the main model
        from model import main as model_main
        model_main()
    except ImportError as e:
        print(f"❌ Error importing model: {e}")
        print("Please ensure all dependencies are installed:")
        print("pip install -r requirements.txt")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        print("Please check your setup and try again.")

if __name__ == "__main__":
    main()
