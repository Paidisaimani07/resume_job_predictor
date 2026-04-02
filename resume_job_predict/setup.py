#!/usr/bin/env python3
"""
Quick Setup Script for Resume Job Predictor
Installs required dependencies and checks environment
"""

import sys
import subprocess
import os

def run_command(cmd, description):
    """Run a command and handle errors"""
    print(f"\n📦 {description}...")
    try:
        subprocess.check_call(cmd, shell=True)
        print(f"✅ {description} completed!")
        return True
    except subprocess.CalledProcessError:
        print(f"❌ {description} failed!")
        return False

def main():
    print("""
    ╔════════════════════════════════════════╗
    ║  Resume Job Predictor - Setup Guide   ║
    ╚════════════════════════════════════════╝
    """)
    
    # Check Python version
    print(f"🐍 Python version: {sys.version}")
    if sys.version_info < (3, 7):
        print("❌ Python 3.7+ is required!")
        sys.exit(1)
    
    # Install requirements
    if not run_command("pip install -r requirements.txt", "Installing Python dependencies"):
        print("⚠️  Some dependencies may not have installed correctly")
    
    # Create uploads directory
    os.makedirs('uploads', exist_ok=True)
    print("✅ Uploads directory ready")
    
    # Download spaCy model
    print("\n🔄 Optional: Setting up spaCy model for better text processing...")
    run_command("python -m spacy download en_core_web_sm", "Installing spaCy model")
    
    print(f"""
    ╔════════════════════════════════════════╗
    ║     Setup Complete! 🎉                ║
    ╚════════════════════════════════════════╝
    
    🚀 To start the application, run:
       
       python app.py
    
    Then open your browser to:
       
       http://localhost:5000
    
    📖 For more information, see README.md
    """)

if __name__ == '__main__':
    main()
