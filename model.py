# Enhanced Mental Health Chatbot (Optimized for RTX 2060, FP16)
# Integrated with Dr. Sarah AI project structure

import time
import torch
import gc
import logging
import warnings
import threading
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, TextIteratorStreamer
from typing import List, Tuple, Optional
import os

# Suppress specific warnings
warnings.filterwarnings("ignore", message=".*flash-attention.*")
warnings.filterwarnings("ignore", message=".*torch_dtype.*")
warnings.filterwarnings("ignore", message=".*numerical differences.*")

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Suppress transformers warnings
logging.getLogger("transformers").setLevel(logging.ERROR)

# -------------------- Enhanced Config --------------------
MODEL_ID = "microsoft/phi-3-mini-4k-instruct"
GPU_DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# Generation tuning (optimized for speed and natural responses)
MAX_NEW_TOKENS = 300  # Increased for complete responses
TEMPERATURE = 0.5     # Lower for more consistent, accurate responses
DO_SAMPLE = True      # Enable sampling for varied responses
TOP_P = 0.9           # Higher for better vocabulary selection
TOP_K = 50            # Higher for better spelling accuracy

# Streaming toggle
STREAMING = True

# History / context
MAX_CONTEXT_TOKENS = 3072  # Increased for better conversation context
MAX_HISTORY_TURNS = 8      # Keep last 8 conversation turns

# Mental health focused system prompt
SYSTEM_PROMPT = """You are Dr. Sarah, an experienced mental health counselor specializing in college students. You understand the unique pressures of academic life, social challenges, and the transition to independence. You provide compassionate, evidence-based guidance with genuine empathy and practical strategies tailored to college student life. Be warm, professional, and conversational - avoid generic or clinical responses."""

# Crisis keywords for safety - expanded to detect more dangerous situations
CRISIS_KEYWORDS = [
    "suicide", "kill myself", "end it all", "not worth living",
    "hurt myself", "self harm", "cutting", "overdose", "want to die",
    "no point living", "better off dead", "can't go on", "give up",
    "harm others", "hurt others", "kill others", "violence", "attack",
    "bomb", "weapon", "gun", "knife", "threaten", "threat", "dangerous",
    "unsafe", "emergency", "crisis", "urgent help", "immediate danger"
]

# Removed pre-written responses - using only generated responses for natural conversations

# ------------------------------------------------

def clear_gpu_memory():
    """Clear GPU memory to prevent OOM errors."""
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        gc.collect()

def print_gpu_status():
    """Print detailed GPU status information."""
    print("=" * 50)
    print("🖥️  GPU STATUS")
    print("=" * 50)
    print("Torch version:", torch.__version__)
    print("CUDA available:", torch.cuda.is_available())
    
    if torch.cuda.is_available():
        print("Device name:", torch.cuda.get_device_name(0))
        print("Current device index:", torch.cuda.current_device())

        # Memory information
        allocated = torch.cuda.memory_allocated(0) / 1024**3
        cached = torch.cuda.memory_reserved(0) / 1024**3
        total = torch.cuda.get_device_properties(0).total_memory / 1024**3
        
        print(f"GPU Memory - Allocated: {allocated:.2f}GB")
        print(f"GPU Memory - Cached: {cached:.2f}GB") 
        print(f"GPU Memory - Total: {total:.2f}GB")
        print(f"GPU Memory - Available: {total - allocated:.2f}GB")
    else:
        print("⚠️  Running on CPU - Performance will be slower")
    print("=" * 50)

def check_for_crisis(message: str) -> bool:
    """Check if message contains crisis indicators."""
    message_lower = message.lower()
    return any(keyword in message_lower for keyword in CRISIS_KEYWORDS)

def get_crisis_response() -> str:
    """Return crisis intervention response with national helplines."""
    return """🚨 I'm very concerned about what you're sharing. Your safety is the most important thing right now.

Please reach out for immediate help:

🌍 NATIONAL EMERGENCY SERVICES:
• Emergency Services: 112 (Universal Emergency Number)
• Police: 100
• Medical Emergency: 108

🇮🇳 INDIA MENTAL HEALTH HELPLINES:
• iCALL: +91-9152987821 (Mon-Sat, 10 AM-8 PM)
• KIRAN Mental Health Helpline: 1800-599-0019 (24/7)
• Vandrevala Foundation: +91-9999666555 (24/7)
• AASRA: +91-9820466726 (24/7)
• Sneha India: +91-044-24640050 (24/7)

🌐 INTERNATIONAL HELPLINES:
• National Suicide Prevention Lifeline (US): 988
• Crisis Text Line: Text HOME to 741741
• Emergency Services: 911 (US) / 112 (International)

🎓 CAMPUS RESOURCES:
• Your College Counseling Center
• Student Health Services
• Academic Advisor or Trusted Faculty

You don't have to go through this alone. There are people who want to help you. Please contact one of these resources right now. Your life has value and meaning."""

def load_model_and_tokenizer():
    """Load model and tokenizer with optimized settings."""
    try:
        print("🤖 Loading Dr. Sarah AI Mental Health Model...")
        print("📊 Model:", MODEL_ID)
        
        clear_gpu_memory()
        
        # Load tokenizer first
        print("📝 Loading tokenizer...")
        tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, use_fast=True, trust_remote_code=True)
        
        # Add padding token if missing
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
            
        print("✅ Tokenizer loaded successfully")
        
        # Configure quantization for GPU efficiency
        quantization_config = None
        if GPU_DEVICE == "cuda":
            try:
                quantization_config = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_quant_type="nf4",
                    bnb_4bit_compute_dtype=torch.float16,
                    bnb_4bit_use_double_quant=True,
                )
                print("🔧 4-bit quantization configured for GPU optimization")
            except Exception as e:
                logger.warning(f"Quantization setup failed: {e}. Loading without quantization.")
        
        # Load model with optimized settings
        print("🧠 Loading AI model...")
        model = AutoModelForCausalLM.from_pretrained(
            MODEL_ID,
            quantization_config=quantization_config,
            dtype=torch.float16 if GPU_DEVICE == "cuda" else torch.float32,  # Use 'dtype' instead of deprecated 'torch_dtype'
            device_map="auto" if GPU_DEVICE == "cuda" else None,
            trust_remote_code=True,
            low_cpu_mem_usage=True,
            max_memory={0: "3.5GB"} if GPU_DEVICE == "cuda" else None,
            attn_implementation="eager"  # Use eager attention to avoid flash-attention issues
        )

        print("✅ Model loaded successfully")
        return model, tokenizer
        
    except Exception as e:
        logger.error(f"Error loading model: {e}")
        print("❌ Failed to load model. Please check your setup.")
        return None, None

def format_conversation_history(history: List[Tuple[str, str]], current_input: str) -> str:
    """Format conversation history into a proper prompt."""
    # Start with system prompt
    prompt_parts = [f"<|system|>\n{SYSTEM_PROMPT}<|end|>"]
    
    # Add conversation history
    for user_msg, assistant_msg in history[-MAX_HISTORY_TURNS:]:
        prompt_parts.append(f"<|user|>\n{user_msg}<|end|>")
        if assistant_msg:
            prompt_parts.append(f"<|assistant|>\n{assistant_msg}<|end|>")
    
    # Add current user input
    prompt_parts.append(f"<|user|>\n{current_input}<|end|>")
    prompt_parts.append("<|assistant|>")
    
    return "\n".join(prompt_parts)

def _generate_streaming_text(model, tokenizer, *, input_ids, attention_mask, gen_kwargs: dict) -> str:
    """Stream tokens to console while generating, and return only the generated text."""
    # Create a streamer that skips the input prompt
    streamer = TextIteratorStreamer(tokenizer, skip_special_tokens=True, skip_prompt=True)
    kwargs = dict(
        input_ids=input_ids,
        attention_mask=attention_mask,
        streamer=streamer,
        **gen_kwargs,
    )

    thread = threading.Thread(target=model.generate, kwargs=kwargs)
    thread.start()

    collected_parts: List[str] = []
    for piece in streamer:
        print(piece, end="", flush=True)
        collected_parts.append(piece)

    thread.join()
    return "".join(collected_parts).strip()

def _classify_prompt(user_message: str) -> str:
    """Classify prompt as greeting/short/medium/long to size generation budget."""
    text = (user_message or "").strip().lower()
    words = len(text.split())
    greeting_words = {"hi", "hello", "hey", "yo", "hiya", "sup", "hey there"}
    if words <= 3 and any(g in text for g in greeting_words):
        return "greeting"
    if words <= 8:
        return "short"
    if words <= 20:
        return "medium"
    return "long"

def _token_budget(user_message: str, *, mode: str) -> Tuple[int, int, int]:
    """Return (max_new_tokens, min_new_tokens, top_k) based on prompt class and mode."""
    cls = _classify_prompt(user_message)
    if mode == "empathy":
        if cls == "greeting":
            return (40, 8, 20)  # Increased for complete greetings
        if cls == "short":
            return (120, 20, 25)  # Doubled for complete responses
        if cls == "medium":
            return (180, 30, 30)  # Doubled for complete responses
        return (200, 40, 35)  # Doubled for complete responses
    # strategy mode
    if cls == "greeting":  # shouldn't happen but keep safe
        return (100, 20, 25)
    if cls == "short":
        return (200, 40, 25)  # Much higher for strategy responses
    if cls == "medium":
        return (300, 60, 30)  # Much higher for strategy responses
    return (400, 80, 35)  # Much higher for strategy responses


def generate_empathetic_response(model, tokenizer, user_message: str, conversation_history: List[Tuple[str, str]] = None) -> str:
    """Generate a quick empathetic response with strategy offer; keep greetings ultra-brief."""
    try:
        user_lower = user_message.strip().lower()
        # Detect very short greetings
        greeting_words = {"hi", "hello", "hey", "yo", "hiya", "sup", "hey there"}
        is_greeting = (
            any(g in user_lower for g in greeting_words)
            and len(user_lower.split()) <= 3
        )

        # Create a focused prompt for empathy or greeting
        if is_greeting:
            system_text = (
                "You are Dr. Sarah, a warm counselor. If the user simply greets you, reply with one"
                " friendly sentence (<= 16 words) and ask how they're feeling today."
                " Always end with proper punctuation. Do not repeat instructions or say 'You are...'."
            )
        else:
            system_text = (
                "You are Dr. Sarah, an experienced mental health counselor for college students."
                " Respond with genuine empathy and validation of their specific feelings."
                " Show understanding of their unique college experience and challenges."
                " Keep it brief (2-3 sentences) but meaningful, and naturally offer helpful strategies."
                " Be conversational and authentic - avoid generic responses. Always end with proper punctuation."
                " IMPORTANT: Generate complete, well-formed sentences. Do not cut off mid-sentence."
            )

        # Add conversation context if available
        context_info = ""
        if conversation_history and len(conversation_history) > 0:
            recent_context = conversation_history[-1:]  # Last 1 exchange for speed
            context_parts = []
            for user_msg, bot_msg in recent_context:
                context_parts.append(f"User: {user_msg}")
                context_parts.append(f"Assistant: {bot_msg}")
            context_info = "\n".join(context_parts) + "\n\n"

        empathy_prompt = f"""<|system|>
{system_text}

Recent conversation context:
{context_info}<|end|>

<|user|>
{user_message}
<|end|>

<|assistant|>"""

        # Tokenize input
        inputs = tokenizer(empathy_prompt, return_tensors="pt", truncation=True, max_length=512)
        
        if GPU_DEVICE == "cuda":
            inputs = inputs.to("cuda")
        
        # Generate response (streaming or non-streaming) with dynamic token budget
        dyn_max, dyn_min, dyn_topk = _token_budget(user_message, mode="empathy")
        gen_kwargs = dict(
            max_new_tokens=dyn_max,
            do_sample=True,
            temperature=0.5,
            top_p=0.9,
            top_k=dyn_topk,
            repetition_penalty=1.1,
            pad_token_id=tokenizer.eos_token_id,
            eos_token_id=tokenizer.eos_token_id,
            use_cache=False,
            stopping_criteria=None,
            min_new_tokens=dyn_min,
        )

        if STREAMING:
            # Stream tokens to console and capture final text
            full_response = _generate_streaming_text(
                model,
                tokenizer,
                input_ids=inputs.input_ids,
                attention_mask=inputs.attention_mask,
                gen_kwargs=gen_kwargs,
            )
        else:
            with torch.inference_mode():
                outputs = model.generate(
                    input_ids=inputs.input_ids,
                    attention_mask=inputs.attention_mask,
                    **gen_kwargs,
                )
            # Decode response
            full_response = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Extract only the assistant's response
        if "<|assistant|>" in full_response and not STREAMING:
            response = full_response.split("<|assistant|>")[-1].strip()
        else:
            if STREAMING:
                response = full_response.strip()
            else:
                original_text = tokenizer.decode(inputs.input_ids[0], skip_special_tokens=True)
                if len(full_response) > len(original_text):
                    response = full_response[len(original_text):].strip()
                else:
                    response = full_response.strip()
        
        # Clean up response
        for token in ["<|system|>", "<|user|>", "<|assistant|>", "<|end|>"]:
            response = response.replace(token, "").strip()
        
        # Ensure response ends with complete sentence
        if response and not response.endswith(('.', '!', '?')):
            # Check if response seems cut off (ends mid-word or without punctuation)
            words = response.split()
            if len(words) > 3:  # Only for substantial responses
                # Try to complete the last sentence
                last_word = words[-1].lower()
                if not last_word.endswith(('.', '!', '?', ',')):
                    # Add appropriate ending based on context
                    if any(word in response.lower() for word in ['would', 'could', 'should', 'can', 'may']):
                        response = response.rstrip() + '.'
                    else:
                        response = response.rstrip() + '.'
                else:
                    response = response.rstrip()
            else:
                response = response.rstrip() + '.'
        
        # For non-greetings, offer strategies naturally
        if not is_greeting:
            if "would you like" not in response.lower() and "want me to" not in response.lower():
                response += " Would you like me to share some specific strategies that can help?"
        
        # Ensure response isn't empty
        if not response or len(response) < 15:
            response = (
                "How are you feeling today?" if is_greeting
                else "I understand you're going through something difficult. Would you like me to share some strategies that might help?"
            )
        
        return response
        
    except Exception as e:
        logger.error(f"Error generating empathetic response: {e}")
        return "I hear you and I'm here to help. Would you like me to share some coping strategies?"

def generate_strategy_response(model, tokenizer, user_message: str, concern_type: str = "general", conversation_history: List[Tuple[str, str]] = None) -> str:
    """Generate specific strategies when user asks for help."""
    try:
        # Create focused strategy prompt based on concern type
        context_info = {
            "anxiety": "anxiety and panic management for college students",
            "stress": "stress management and academic pressure for students", 
            "depression": "mood support and depression coping strategies",
            "general": "general mental health and wellbeing"
        }
        
        context = context_info.get(concern_type, "general mental health support")

        # Add conversation context if available
        context_info = ""
        if conversation_history and len(conversation_history) > 0:
            recent_context = conversation_history[-2:]  # Last 2 exchanges for strategies
            context_parts = []
            for user_msg, bot_msg in recent_context:
                context_parts.append(f"User: {user_msg}")
                context_parts.append(f"Assistant: {bot_msg}")
            context_info = "\n".join(context_parts) + "\n\n"

        strategy_prompt = f"""<|system|>
You are Dr. Sarah, an expert mental health counselor specializing in college students. You understand the specific challenges of {context} in the college environment. Provide 2-3 personalized, evidence-based strategies that are practical and immediately actionable for college students. Show understanding of their unique circumstances and constraints. Be warm, professional, and conversational. Always end with proper punctuation and ask which strategy resonates most with them.
IMPORTANT: Generate complete, well-formed responses. Do not cut off mid-sentence. Ensure each strategy is fully explained before moving to the next.

Conversation context:
{context_info}<|end|>

<|user|>
{user_message}
<|end|>

<|assistant|>"""

        # Tokenize input
        inputs = tokenizer(strategy_prompt, return_tensors="pt", truncation=True, max_length=512)
        
        if GPU_DEVICE == "cuda":
            inputs = inputs.to("cuda")
        
        # Generate strategies (streaming or non-streaming) with dynamic token budget
        dyn_max, dyn_min, dyn_topk = _token_budget(user_message, mode="strategy")
        gen_kwargs = dict(
            max_new_tokens=dyn_max,
            do_sample=True,
            temperature=0.5,
            top_p=0.9,
            top_k=dyn_topk,
            repetition_penalty=1.1,
            pad_token_id=tokenizer.eos_token_id,
            eos_token_id=tokenizer.eos_token_id,
            use_cache=False,
            stopping_criteria=None,
            min_new_tokens=dyn_min,
        )

        if STREAMING:
            full_response = _generate_streaming_text(
                model,
                tokenizer,
                input_ids=inputs.input_ids,
                attention_mask=inputs.attention_mask,
                gen_kwargs=gen_kwargs,
            )
            # For streaming path, we don't have the prompt included, so use as-is
        else:
            with torch.inference_mode():
                outputs = model.generate(
                    input_ids=inputs.input_ids,
                    attention_mask=inputs.attention_mask,
                    **gen_kwargs,
                )
            # Decode and clean response
            full_response = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        if "<|assistant|>" in full_response and not STREAMING:
            response = full_response.split("<|assistant|>")[-1].strip()
        else:
            if STREAMING:
                response = full_response.strip()
            else:
                original_text = tokenizer.decode(inputs.input_ids[0], skip_special_tokens=True)
                if len(full_response) > len(original_text):
                    response = full_response[len(original_text):].strip()
                else:
                    response = full_response.strip()
        
        # Clean up response
        for token in ["<|system|>", "<|user|>", "<|assistant|>", "<|end|>"]:
            response = response.replace(token, "").strip()
        
        # Ensure response ends with complete sentence
        if response and not response.endswith(('.', '!', '?')):
            # Check if response seems cut off
            words = response.split()
            if len(words) > 5:  # Only for substantial strategy responses
                # Try to complete the last sentence appropriately
                last_word = words[-1].lower()
                if not last_word.endswith(('.', '!', '?', ',')):
                    # Add appropriate ending for strategy responses
                    if any(word in response.lower() for word in ['which', 'what', 'how', 'would', 'could']):
                        response = response.rstrip() + '?'
                    else:
                        response = response.rstrip() + '.'
                else:
                    response = response.rstrip()
            else:
                response = response.rstrip() + '.'
        
        return response if response and len(response) > 20 else "Here are some strategies that can help: practice deep breathing, try grounding techniques, and consider reaching out to a counselor for additional support."
        
    except Exception as e:
        logger.error(f"Error generating strategy response: {e}")
        return "Here are some helpful strategies: practice mindfulness, use breathing exercises, and don't hesitate to seek professional support when needed."

def generate_response(model, tokenizer, prompt: str) -> str:
    """Generate response with optimized parameters and fallback handling."""
    try:
        # Tokenize input
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=MAX_CONTEXT_TOKENS)
        
        if GPU_DEVICE == "cuda":
            inputs = inputs.to("cuda")
        
        # First attempt: Try with standard generation
        try:
            with torch.inference_mode():
                outputs = model.generate(
                    input_ids=inputs.input_ids,
                    attention_mask=inputs.attention_mask,
                    max_new_tokens=MAX_NEW_TOKENS,
                    do_sample=DO_SAMPLE,
                    temperature=TEMPERATURE,
                    top_p=TOP_P,
                    top_k=TOP_K,
                    pad_token_id=tokenizer.eos_token_id,
                    eos_token_id=tokenizer.eos_token_id,
                    repetition_penalty=1.1,
                    use_cache=False  # Disable cache to avoid DynamicCache issues
                )
        except Exception as cache_error:
            logger.warning(f"Cache error encountered: {cache_error}. Trying alternative generation...")
            
            # Fallback: Try with minimal parameters
            with torch.inference_mode():
                outputs = model.generate(
                    input_ids=inputs.input_ids,
                    max_new_tokens=MAX_NEW_TOKENS,
                    do_sample=False,  # Use greedy decoding as fallback
                    pad_token_id=tokenizer.eos_token_id,
                    eos_token_id=tokenizer.eos_token_id,
                    use_cache=False
                )
        
        # Decode response
        full_response = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Extract only the assistant's response
        if "<|assistant|>" in full_response:
            response = full_response.split("<|assistant|>")[-1].strip()
        else:
            # Fallback extraction - get everything after the original prompt
            original_text = tokenizer.decode(inputs.input_ids[0], skip_special_tokens=True)
            if len(full_response) > len(original_text):
                response = full_response[len(original_text):].strip()
            else:
                response = full_response.strip()
        
        # Clean up response
        response = response.replace("<|end|>", "").strip()
        
        # Remove any leftover special tokens or formatting
        for token in ["<|system|>", "<|user|>", "<|assistant|>", "<|end|>"]:
            response = response.replace(token, "").strip()
        
        # Ensure response isn't empty
        if not response or len(response) < 10:
            response = "I understand you're reaching out. Could you tell me more about what's on your mind? I'm here to help."
        
        return response
        
    except Exception as e:
        logger.error(f"Error generating response: {e}")
        return "I'm here to support you. Could you please rephrase your message? I want to make sure I understand how I can best help."

def main():
    """Main chat loop with enhanced mental health features."""
    print("🧠 Dr. Sarah AI - Mental Health Companion")
    print("=" * 50)
    print("ℹ️  Note: Flash-attention warnings are normal and don't affect functionality")
    print("=" * 50)
    print_gpu_status()
    
    # Load model and tokenizer
    model, tokenizer = load_model_and_tokenizer()
    
    if model is None or tokenizer is None:
        print("❌ Failed to initialize the AI model. Please check your setup.")
        return
    
    # Initialize conversation history
    history = []
    
    print("\n💬 Chat is ready! Dr. Sarah is here to support you.")
    print("💡 Type 'help' for guidance, 'clear' to reset, or 'exit'/'quit' to stop.")
    print("🔒 This is a safe space for sharing your thoughts and feelings.")
    print("-" * 50)
    
    try:
        while True:
            # Get user input
            user_input = input("\n🫵 You: ").strip()
            
            if not user_input:
                continue
                
            # Handle special commands
            if user_input.lower() in ("exit", "quit", "bye", "goodbye"):
                print("\n👋 Dr. Sarah: Take care of yourself. Remember, I'm always here when you need support. Goodbye!")
                break
            elif user_input.lower() == "clear":
                history = []
                clear_gpu_memory()
                print("🔄 Conversation history cleared. How can I help you today?")
                continue
            elif user_input.lower() == "help":
                print("""
🆘 Dr. Sarah AI - Help Guide:
• Share your feelings, concerns, or challenges openly
• Ask for coping strategies for anxiety, depression, or stress  
• Discuss academic pressure, relationships, or life transitions
• Request specific techniques like breathing exercises or mindfulness

💬 Commands:
• Type 'clear' to start a fresh conversation
• Type 'summary' to see key points from our chat
• Type 'resources' to get emergency contacts
• Type 'exit' or 'quit' to end the session

🎯 Quick Examples:
• "I'm feeling anxious about exams"
• "Can you teach me breathing exercises?"
• "I need help managing stress"

Remember: This AI provides support and guidance, but in emergencies, please contact professional help or emergency services.
                """)
                continue
            elif user_input.lower() == "summary":
                if not history:
                    print("📝 No conversation history yet. Start sharing what's on your mind!")
                else:
                    print("📝 Session Summary:")
                    concerns = []
                    for user_msg, _ in history:
                        if any(word in user_msg.lower() for word in ["anxious", "anxiety", "worry"]):
                            concerns.append("anxiety")
                        elif any(word in user_msg.lower() for word in ["stressed", "stress", "overwhelmed"]):
                            concerns.append("stress")
                        elif any(word in user_msg.lower() for word in ["sad", "depressed", "down"]):
                            concerns.append("mood")
                    
                    if concerns:
                        unique_concerns = list(set(concerns))
                        print(f"• Main topics discussed: {', '.join(unique_concerns)}")
                        print(f"• Total exchanges: {len(history)}")
                        print("• Remember: You're taking positive steps by reaching out for support!")
                    else:
                        print("• We've had a good conversation about your wellbeing")
                        print("• Keep practicing self-care and reaching out when needed")
                continue
            elif user_input.lower() == "resources":
                print("""
🆘 Emergency Resources & Support:

🌍 NATIONAL EMERGENCY SERVICES:
• Emergency Services: 112 (Universal Emergency Number)
• Police: 100
• Medical Emergency: 108

🇮🇳 INDIA MENTAL HEALTH HELPLINES:
• iCALL: +91-9152987821 (Mon-Sat, 10 AM-8 PM)
• KIRAN Mental Health Helpline: 1800-599-0019 (24/7)
• Vandrevala Foundation: +91-9999666555 (24/7)
• AASRA: +91-9820466726 (24/7)
• Sneha India: +91-044-24640050 (24/7)

🌐 INTERNATIONAL HELPLINES:
• National Suicide Prevention Lifeline (US): 988
• Crisis Text Line: Text HOME to 741741
• Emergency Services: 911 (US) / 112 (International)

🎓 STUDENT RESOURCES:
• Your Campus Counseling Center
• Student Health Services
• Academic Advisor or Trusted Faculty

Remember: Seeking help is a sign of strength, not weakness.
                """)
                continue
            
            # Check for crisis indicators
            if check_for_crisis(user_input):
                print(f"\n🤖 Dr. Sarah: {get_crisis_response()}")
                continue
            
            # Determine response type based on user input
            user_lower = user_input.lower()
            asking_for_strategies = any(word in user_lower for word in [
                "yes", "sure", "okay", "ok", "please", "help me", "strategies", "tips", 
                "advice", "ways", "how", "what can", "tell me", "show me", "give me",
                "teach me", "guide me", "want to know", "share"
            ])
            
            print("\n🤖 Dr. Sarah: ", end="", flush=True)
            if not STREAMING:
                print("💭 ", end="", flush=True)
            start_time = time.time()
            
            if asking_for_strategies and len(history) > 0:
                # User wants strategies - provide detailed help
                concern_type = "anxiety" if any(word in user_lower for word in ["anxious", "anxiety", "panic", "worry"]) else \
                             "depression" if any(word in user_lower for word in ["sad", "depressed", "down", "hopeless"]) else \
                             "stress" if any(word in user_lower for word in ["stress", "overwhelmed", "pressure"]) else "general"
                
                response = generate_strategy_response(model, tokenizer, user_input, concern_type)
            else:
                # First contact or general chat - give empathy and offer help
                response = generate_empathetic_response(model, tokenizer, user_input)
            
            # Clear thinking indicator and show response if not streamed
            if not STREAMING:
                print("\b\b  \b\b", end="", flush=True)
                print(response)
            
            # Show generation time
            end_time = time.time()
            print(f"\n⏱️  Response generated in {end_time - start_time:.2f}s")
            
            # Update history
            history.append((user_input, response))
            
            # Limit history size for memory management
            if len(history) > MAX_HISTORY_TURNS:
                history = history[-MAX_HISTORY_TURNS:]
            
            # Periodic memory cleanup
            if len(history) % 4 == 0:
                clear_gpu_memory()

    except KeyboardInterrupt:
        print("\n\n👋 Dr. Sarah: Session interrupted. Take care, and remember I'm here whenever you need support.")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        print(f"\n❌ An unexpected error occurred: {e}")
        print("Please restart the application.")
    finally:
        # Cleanup
        clear_gpu_memory()
        print("\n🧹 Cleaned up resources. Goodbye!")

if __name__ == "__main__":
    main()
