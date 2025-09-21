# 🧠 Dr. Sarah AI - Clean Project Structure

## 📁 Final Organized Structure

```
Dr_Sarah_AI/
├── 📄 Core Files
│   ├── model.py                    # Main AI chatbot logic
│   ├── README.md                   # Project documentation
│   └── requirements.txt            # Python dependencies
│
├── 🚀 Launcher Scripts
│   ├── start_dr_sarah.py           # Console chatbot launcher
│   ├── start_dr_sarah.bat          # Windows console launcher
│   ├── start_web_dr_sarah.py       # Web interface launcher (production)
│   ├── start_web_dr_sarah.bat      # Windows web launcher
│   ├── start_web_dr_sarah_dev.py   # Web interface launcher (development)
│   └── start_web_dr_sarah_dev.bat  # Windows dev launcher
│
└── 📁 src/
    ├── 🔧 backend/
    │   └── enhanced_api.py          # Flask API server
    │
    ├── 🎨 frontend/
    │   ├── index.html               # Main web interface
    │   ├── script.js                # Frontend JavaScript
    │   └── styles.css               # Styling and animations
    │
    ├── 📚 data/
    │   ├── 01_anxiety_and_panic/    # Anxiety management resources
    │   ├── 02_low_mood_and_depression/ # Depression support materials
    │   ├── 03_exam_and_academic_stress/ # Academic stress resources
    │   ├── 04_parental_and_social_pressure/ # Social pressure support
    │   ├── 05_understanding_mental_health/ # Mental health education
    │   ├── 06_college_specific_info/ # Campus-specific resources
    │   ├── chroma_db/               # Vector database for knowledge
    │   └── resources/               # PDF resources and references
    │
    └── 📖 docs/
        └── PROJECT_OVERVIEW.txt     # Technical project overview
```

## ✅ What Was Cleaned Up

### 🗑️ Removed Files:
- **Redundant Scripts**: `check_status.py`, `gpu_check.py`, `test_fast_responses.py`
- **Temporary Documentation**: `FINAL_SETUP_SUMMARY.md`, `PROJECT_STRUCTURE.md`
- **Duplicate Requirements**: `requirements_flask.txt`, `requirements_voice.txt`
- **Unused Backend Files**: Old Flask apps, voice services, data processors
- **Test Files**: `src/tests/` directory with test scripts
- **Redundant Documentation**: Build guides, button guides, voice setup guides
- **Generated Files**: `__pycache__/` directories

### 📁 Kept Essential Files:
- **Core AI Logic**: `model.py` (main chatbot)
- **Web Interface**: Flask API + HTML/CSS/JS frontend
- **Launcher Scripts**: Console and web interface starters
- **Mental Health Data**: Organized knowledge base
- **Documentation**: Main README and project overview

## 🚀 How to Use

### Console Interface:
```bash
python start_dr_sarah.py
```

### Web Interface (Production):
```bash
python start_web_dr_sarah.py
# Open http://localhost:5000
```

### Web Interface (Development):
```bash
python start_web_dr_sarah_dev.py
# Open http://localhost:5000
```

### Windows Users:
- Double-click the `.bat` files for easy launching

## 🎯 Key Features

- **🧠 AI-Powered**: Microsoft Phi-3 Mini with 4-bit quantization
- **⚡ Fast Responses**: 2-5 seconds (empathy), 3-7 seconds (strategies)
- **🚨 Crisis Detection**: Real-time safety monitoring with emergency resources
- **💬 Two-Stage System**: Quick empathy → Detailed strategies
- **🌐 Web Interface**: Modern UI with streaming responses
- **📱 Mobile Responsive**: Works on all devices
- **🎓 College-Focused**: Specialized for student mental health

## 🔧 Technical Details

- **Model**: Microsoft Phi-3 Mini 4K Instruct
- **Hardware**: Optimized for RTX 2060+ (3.5GB VRAM)
- **Framework**: Flask + HTML/CSS/JavaScript
- **Database**: ChromaDB for knowledge retrieval
- **Safety**: Comprehensive crisis detection and emergency resources

---

**Built with ❤️ for student mental health support**
