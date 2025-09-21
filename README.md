# 🧠 Dr. Sarah AI - Mental Health Companion

An advanced AI mental health chatbot designed specifically for college students, powered by Microsoft Phi-3 with intelligent conversation management.

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- NVIDIA GPU with 4GB+ VRAM (RTX 2060 or better)
- CUDA Toolkit installed

### Installation
```bash
# Install dependencies
pip install -r requirements.txt

# Start the console chatbot
python start_dr_sarah.py

# Start the web interface (production mode - recommended)
python start_web_dr_sarah.py
# Then open http://localhost:5000 in your browser

# Start the web interface (development mode - with debug)
python start_web_dr_sarah_dev.py
# ⚠️ Note: Development mode enables auto-reload which reloads the model when files change
```

## ✨ Features

### 🎯 **Intelligent Conversations**
- **Two-stage response system**: Quick empathy → Detailed strategies
- **Natural language generation**: No pre-written responses
- **Context-aware**: Remembers conversation history
- **Crisis detection**: Automatic safety interventions

### 🧠 **Mental Health Focus**
- Anxiety and panic management
- Depression and mood support  
- Academic stress guidance
- Evidence-based coping strategies
- College-specific advice

### ⚡ **Performance Optimized**
- 4-bit quantization for RTX 2060
- 2-5 second response times
- Memory efficient (3.5GB VRAM)
- GPU acceleration with fallbacks

### 💬 **Interactive Commands**
- `help` - Show usage guide
- `summary` - Session overview
- `resources` - Emergency contacts
- `clear` - Reset conversation
- `exit` - End session

## 🎮 Usage Examples

```
You: I'm feeling anxious about my exams
Dr. Sarah: I understand that exam anxiety can feel overwhelming, especially when you're putting so much pressure on yourself to succeed. It's completely normal to feel this way - many students experience these feelings. Would you like me to share some specific techniques that can help manage exam anxiety?

You: Yes, please share some strategies
Dr. Sarah: Here are some evidence-based strategies for exam anxiety:

1. **Progressive Study Planning**: Break your study material into small, manageable chunks and create a realistic timeline...
2. **Breathing Techniques**: Try the 4-7-8 method - breathe in for 4 counts, hold for 7, exhale for 8...
3. **Positive Visualization**: Spend 5 minutes daily visualizing yourself feeling calm and confident during the exam...

Which of these strategies feels most manageable for you to try first?
```

## 🛠️ Technical Details

### **Model Configuration**
- **Base Model**: Microsoft Phi-3 Mini 4K Instruct
- **Quantization**: 4-bit (BitsAndBytes)
- **Context Length**: 3072 tokens
- **Generation**: Temperature 0.7, Top-p 0.9

### **System Requirements**
- **Minimum**: RTX 2060 (6GB VRAM)
- **Recommended**: RTX 3060+ (8GB+ VRAM)
- **CPU Fallback**: Available but slower

### **Response System**
1. **Empathetic Response** (2-5s): Validation + offer help
2. **Strategy Response** (3-7s): Detailed coping techniques
3. **Crisis Response** (instant): Safety resources

## 🔒 Safety Features

### **Crisis Detection**
Automatically detects concerning language and provides:
- Immediate safety resources
- Crisis hotline numbers
- Emergency contact guidance
- Professional help referrals

### **Professional Boundaries**
- Clear AI limitations
- Encourages professional help
- Emergency resource provision
- Ethical response guidelines

## 📊 Performance Metrics

- **Response Time**: 2-5 seconds (empathy), 3-7 seconds (strategies)
- **Memory Usage**: ~3.5GB VRAM
- **Context Retention**: 8 conversation turns
- **Accuracy**: Evidence-based mental health guidance

## 🆘 Emergency Resources

**Crisis Support:**
- National Suicide Prevention Lifeline: 988
- Crisis Text Line: Text HOME to 741741
- Emergency Services: 911

**Mental Health Resources:**
- SAMHSA National Helpline: 1-800-662-4357
- National Alliance on Mental Illness: 1-800-950-6264

## 📝 Project Structure

```
Dr_Sarah_AI/
├── model.py                 # Main chatbot logic
├── start_dr_sarah.py       # Clean startup script
├── start_dr_sarah.bat      # Windows launcher
├── check_status.py         # System verification
├── test_fast_responses.py  # Performance testing
├── requirements.txt        # Dependencies
└── src/                    # Additional resources
    ├── data/              # Mental health knowledge base
    ├── backend/           # Flask integration (optional)
    └── frontend/          # Web interface (optional)
```

## 🔧 Troubleshooting

### **Common Issues:**
- **Import errors**: Restart IDE, check Python interpreter
- **CUDA errors**: Verify GPU drivers and CUDA installation  
- **Memory errors**: Reduce context length or use CPU mode
- **Slow responses**: Check GPU utilization and memory

### **Performance Tips:**
- Close other GPU applications
- Use the clean startup script
- Monitor GPU memory usage
- Clear conversation history periodically

## 🎯 Future Enhancements

- Voice input/output integration
- Multi-language support
- Advanced conversation analytics
- Integration with campus resources
- Mobile app development

---

**Built with ❤️ for student mental health support**

*Powered by Microsoft Phi-3 AI • Optimized for NVIDIA RTX GPUs*

⚠️ **Disclaimer**: This AI provides support and guidance, but is not a replacement for professional mental health care. In emergencies, please contact professional help or emergency services immediately.
