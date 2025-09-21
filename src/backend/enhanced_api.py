"""
Enhanced Flask API for Dr. Sarah AI Mental Health Chatbot
Integrates the improved model.py with streaming support
"""

from flask import Flask, request, jsonify, Response, send_from_directory
from flask_cors import CORS
import logging
import json
import sys
import os
import time
from datetime import datetime
import traceback

# Add the project root directory to Python path to import model.py
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(project_root)

# Debug: Print paths to verify they're correct
print(f"🔍 Project root: {project_root}")
print(f"🔍 Model.py path: {os.path.join(project_root, 'model.py')}")
print(f"🔍 Model.py exists: {os.path.exists(os.path.join(project_root, 'model.py'))}")

try:
    from model import (
        load_model_and_tokenizer, 
        generate_empathetic_response, 
        generate_strategy_response,
        check_for_crisis,
        get_crisis_response,
        clear_gpu_memory,
        _token_budget
    )
    import torch
    import threading
    from transformers import TextIteratorStreamer
    print("✅ Model imports successful!")
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Available files in project root:")
    try:
        for f in os.listdir(project_root):
            if f.endswith('.py'):
                print(f"  - {f}")
    except:
        pass
    raise

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Global model instances with caching
model = None
tokenizer = None
model_loaded = False
conversation_history = {}

def initialize_model():
    """Initialize the model and tokenizer with caching to prevent double loading."""
    global model, tokenizer, model_loaded
    
    # Return cached model if already loaded
    if model_loaded and model is not None and tokenizer is not None:
        logger.info("🔄 Using cached model (already loaded)")
        return True
    
    try:
        logger.info("🤖 Initializing Dr. Sarah AI Enhanced Model...")
        model, tokenizer = load_model_and_tokenizer()
        
        if model is None or tokenizer is None:
            logger.error("❌ Failed to load model or tokenizer")
            model_loaded = False
            return False
            
        model_loaded = True
        logger.info("✅ Enhanced model initialized successfully!")
        return True
    except Exception as e:
        logger.error(f"❌ Model initialization failed: {e}")
        logger.error(traceback.format_exc())
        model_loaded = False
        return False

@app.route('/')
def index():
    """Serve the main HTML page."""
    return send_from_directory('../frontend', 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    """Serve static files (CSS, JS, etc.)."""
    return send_from_directory('../frontend', filename)

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None,
        'timestamp': datetime.now().isoformat(),
        'version': 'enhanced-v2.0'
    })

@app.route('/api/chat', methods=['POST'])
def chat():
    """Main chat endpoint with enhanced model."""
    try:
        if model is None or tokenizer is None:
            return jsonify({
                'error': 'Model not initialized',
                'message': 'Please wait for the model to load.'
            }), 503

        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({'error': 'No message provided'}), 400

        user_message = data['message'].strip()
        user_id = data.get('user_id', 'anonymous')
        
        if not user_message:
            return jsonify({'error': 'Empty message'}), 400

        # Get or create conversation history for this user
        if user_id not in conversation_history:
            conversation_history[user_id] = []

        history = conversation_history[user_id]

        # Check for crisis situations first
        if check_for_crisis(user_message):
            crisis_response = get_crisis_response()
            
            # Add to history
            history.append((user_message, crisis_response))
            conversation_history[user_id] = history[-8:]  # Keep last 8 turns
            
            return jsonify({
                'response': crisis_response,
                'type': 'crisis',
                'timestamp': datetime.now().isoformat(),
                'response_time': 0.1,
                'user_id': user_id
            })

        # Determine response type based on user input and history
        user_lower = user_message.lower()
        asking_for_strategies = any(word in user_lower for word in [
            "yes", "sure", "okay", "ok", "please", "help me", "strategies", "tips", 
            "advice", "ways", "how", "what can", "tell me", "show me", "give me",
            "teach me", "guide me", "want to know", "share"
        ])

        start_time = datetime.now()

        if asking_for_strategies and len(history) > 0:
            # User wants strategies - provide detailed help
            concern_type = "anxiety" if any(word in user_lower for word in ["anxious", "anxiety", "panic", "worry"]) else \
                         "depression" if any(word in user_lower for word in ["sad", "depressed", "down", "hopeless"]) else \
                         "stress" if any(word in user_lower for word in ["stress", "overwhelmed", "pressure"]) else "general"
            
            response = generate_strategy_response(model, tokenizer, user_message, concern_type)
            response_type = 'strategy'
        else:
            # First contact or general chat - give empathy and offer help
            response = generate_empathetic_response(model, tokenizer, user_message)
            response_type = 'empathy'

        end_time = datetime.now()
        response_time = (end_time - start_time).total_seconds()

        # Add to conversation history
        history.append((user_message, response))
        conversation_history[user_id] = history[-8:]  # Keep last 8 turns

        return jsonify({
            'response': response,
            'type': response_type,
            'timestamp': end_time.isoformat(),
            'response_time': response_time,
            'user_id': user_id,
            'model': 'phi-3-mini-enhanced'
        })

    except Exception as e:
        logger.error(f"Chat error: {e}")
        logger.error(traceback.format_exc())
        return jsonify({
            'error': 'Internal server error',
            'message': 'I apologize, but I encountered an error. Please try again.'
        }), 500

def _stream_empathetic_response_real(model, tokenizer, user_message, conversation_history=None):
    """Real-time streaming empathetic response using model.py streaming capabilities."""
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
        
        if torch.cuda.is_available():
            inputs = inputs.to("cuda")
        
        # Generate response with streaming using model.py parameters
        from model import _token_budget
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

        # Use TextIteratorStreamer for real-time streaming
        streamer = TextIteratorStreamer(tokenizer, skip_special_tokens=True, skip_prompt=True)
        kwargs = dict(
            input_ids=inputs.input_ids,
            attention_mask=inputs.attention_mask,
            streamer=streamer,
            **gen_kwargs,
        )

        thread = threading.Thread(target=model.generate, kwargs=kwargs)
        thread.start()

        collected_parts = []
        
        try:
            for piece in streamer:
                collected_parts.append(piece)
                # Yield each token piece immediately
                yield {'content': piece, 'done': False}
        finally:
            thread.join()
        
        # Return the full collected response
        full_response = "".join(collected_parts).strip()
        
        # Clean up response
        for token in ["<|system|>", "<|user|>", "<|assistant|>", "<|end|>"]:
            full_response = full_response.replace(token, "").strip()
        
        # Ensure response ends with complete sentence
        if full_response and not full_response.endswith(('.', '!', '?')):
            sentences = full_response.split('.')
            if len(sentences) > 1:
                full_response = '.'.join(sentences[:-1]) + '.'
            else:
                full_response = full_response.rstrip() + '.'
        
        # For non-greetings, offer strategies naturally
        if not is_greeting:
            if "would you like" not in full_response.lower() and "want me to" not in full_response.lower():
                full_response += " Would you like me to share some specific strategies that can help?"
        
        # Ensure response isn't empty
        if not full_response or len(full_response) < 15:
            full_response = (
                "How are you feeling today?" if is_greeting
                else "I understand you're going through something difficult. Would you like me to share some strategies that might help?"
            )
        
        yield {'content': '', 'done': True, 'full_response': full_response}
        
    except Exception as e:
        logger.error(f"Error in empathetic streaming: {e}")
        fallback_response = "I hear you and I'm here to help. Would you like me to share some coping strategies?"
        yield {'content': '', 'done': True, 'full_response': fallback_response}

def _stream_strategy_response_real(model, tokenizer, user_message, concern_type="general", conversation_history=None):
    """Real-time streaming strategy response using model.py streaming capabilities."""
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
        context_info_str = ""
        if conversation_history and len(conversation_history) > 0:
            recent_context = conversation_history[-2:]  # Last 2 exchanges for strategies
            context_parts = []
            for user_msg, bot_msg in recent_context:
                context_parts.append(f"User: {user_msg}")
                context_parts.append(f"Assistant: {bot_msg}")
            context_info_str = "\n".join(context_parts) + "\n\n"

        strategy_prompt = f"""<|system|>
You are Dr. Sarah, an expert mental health counselor specializing in college students. You understand the specific challenges of {context} in the college environment. Provide 2-3 personalized, evidence-based strategies that are practical and immediately actionable for college students. Show understanding of their unique circumstances and constraints. Be warm, professional, and conversational. Always end with proper punctuation and ask which strategy resonates most with them.

Conversation context:
{context_info_str}<|end|>

<|user|>
{user_message}
<|end|>

<|assistant|>"""

        # Tokenize input
        inputs = tokenizer(strategy_prompt, return_tensors="pt", truncation=True, max_length=512)
        
        if torch.cuda.is_available():
            inputs = inputs.to("cuda")
        
        # Generate strategies with streaming using model.py parameters
        from model import _token_budget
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

        # Use TextIteratorStreamer for real-time streaming
        streamer = TextIteratorStreamer(tokenizer, skip_special_tokens=True, skip_prompt=True)
        kwargs = dict(
            input_ids=inputs.input_ids,
            attention_mask=inputs.attention_mask,
            streamer=streamer,
            **gen_kwargs,
        )

        thread = threading.Thread(target=model.generate, kwargs=kwargs)
        thread.start()

        collected_parts = []
        
        try:
            for piece in streamer:
                collected_parts.append(piece)
                # Yield each token piece immediately
                yield {'content': piece, 'done': False}
        finally:
            thread.join()
        
        # Return the full collected response
        full_response = "".join(collected_parts).strip()
        
        # Clean up response
        for token in ["<|system|>", "<|user|>", "<|assistant|>", "<|end|>"]:
            full_response = full_response.replace(token, "").strip()
        
        # Ensure response ends with complete sentence
        if full_response and not full_response.endswith(('.', '!', '?')):
            sentences = full_response.split('.')
            if len(sentences) > 1:
                full_response = '.'.join(sentences[:-1]) + '.'
            else:
                full_response = full_response.rstrip() + '.'
        
        yield {'content': '', 'done': True, 'full_response': full_response}
        
    except Exception as e:
        logger.error(f"Error in strategy streaming: {e}")
        fallback_response = "Here are some helpful strategies: practice mindfulness, use breathing exercises, and don't hesitate to seek professional support when needed."
        yield {'content': '', 'done': True, 'full_response': fallback_response}

@app.route('/api/chat/stream', methods=['POST'])
def chat_stream():
    """Real-time streaming chat endpoint."""
    try:
        if model is None or tokenizer is None:
            return jsonify({'error': 'Model not initialized'}), 503

        data = request.get_json()
        user_message = data['message'].strip()
        user_id = data.get('user_id', 'anonymous')

        def generate_stream():
            try:
                # Get conversation history
                if user_id not in conversation_history:
                    conversation_history[user_id] = []
                history = conversation_history[user_id]

                # Check for crisis
                if check_for_crisis(user_message):
                    crisis_response = get_crisis_response()
                    history.append((user_message, crisis_response))
                    conversation_history[user_id] = history[-8:]
                    
                    yield f"data: {json.dumps({'type': 'crisis', 'content': crisis_response, 'done': True})}\n\n"
                    return

                # Determine response type
                user_lower = user_message.lower()
                asking_for_strategies = any(word in user_lower for word in [
                    "yes", "sure", "okay", "ok", "please", "help me", "strategies", "tips"
                ])

                # Use real-time streaming from model.py
                if asking_for_strategies and len(history) > 0:
                    concern_type = "anxiety" if any(word in user_lower for word in ["anxious", "anxiety"]) else \
                                 "depression" if any(word in user_lower for word in ["sad", "depressed"]) else \
                                 "stress" if any(word in user_lower for word in ["stress", "overwhelmed"]) else "general"
                    
                    response_type = 'strategy'
                    logger.info(f"Starting strategy response for concern: {concern_type}")
                    
                    # Use real-time streaming
                    for chunk in _stream_strategy_response_real(model, tokenizer, user_message, concern_type, history):
                        if chunk.get('content'):
                            yield f"data: {json.dumps({'content': chunk['content'], 'done': False})}\n\n"
                        if chunk.get('done'):
                            response = chunk.get('full_response', '')
                            break
                else:
                    response_type = 'empathy'
                    logger.info(f"Starting empathetic response")
                    
                    # Use real-time streaming
                    for chunk in _stream_empathetic_response_real(model, tokenizer, user_message, history):
                        if chunk.get('content'):
                            yield f"data: {json.dumps({'content': chunk['content'], 'done': False})}\n\n"
                        if chunk.get('done'):
                            response = chunk.get('full_response', '')
                            break

                # Add to history
                history.append((user_message, response))
                conversation_history[user_id] = history[-8:]

                # Send completion signal
                yield f"data: {json.dumps({'type': response_type, 'content': '', 'done': True})}\n\n"

            except Exception as e:
                logger.error(f"Streaming error: {e}")
                yield f"data: {json.dumps({'error': str(e), 'done': True})}\n\n"

        return Response(
            generate_stream(),
            mimetype='text/event-stream',
            headers={
                'Cache-Control': 'no-cache',
                'Connection': 'keep-alive',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Cache-Control'
            }
        )

    except Exception as e:
        logger.error(f"Stream setup error: {e}")
        return jsonify({'error': 'Stream setup failed'}), 500

def _stream_empathetic_response_real(model, tokenizer, user_message, conversation_history=None):
    """Real-time streaming empathetic response using model.py streaming capabilities."""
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
        
        if torch.cuda.is_available():
            inputs = inputs.to("cuda")
        
        # Generate response with streaming using model.py parameters
        from model import _token_budget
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

        # Use TextIteratorStreamer for real-time streaming
        streamer = TextIteratorStreamer(tokenizer, skip_special_tokens=True, skip_prompt=True)
        kwargs = dict(
            input_ids=inputs.input_ids,
            attention_mask=inputs.attention_mask,
            streamer=streamer,
            **gen_kwargs,
        )

        thread = threading.Thread(target=model.generate, kwargs=kwargs)
        thread.start()

        collected_parts = []
        
        try:
            for piece in streamer:
                collected_parts.append(piece)
                # Yield each token piece immediately
                yield {'content': piece, 'done': False}
        finally:
            thread.join()
        
        # Return the full collected response
        full_response = "".join(collected_parts).strip()
        
        # Clean up response
        for token in ["<|system|>", "<|user|>", "<|assistant|>", "<|end|>"]:
            full_response = full_response.replace(token, "").strip()
        
        # Ensure response ends with complete sentence
        if full_response and not full_response.endswith(('.', '!', '?')):
            sentences = full_response.split('.')
            if len(sentences) > 1:
                full_response = '.'.join(sentences[:-1]) + '.'
            else:
                full_response = full_response.rstrip() + '.'
        
        # For non-greetings, offer strategies naturally
        if not is_greeting:
            if "would you like" not in full_response.lower() and "want me to" not in full_response.lower():
                full_response += " Would you like me to share some specific strategies that can help?"
        
        # Ensure response isn't empty
        if not full_response or len(full_response) < 15:
            full_response = (
                "How are you feeling today?" if is_greeting
                else "I understand you're going through something difficult. Would you like me to share some strategies that might help?"
            )
        
        yield {'content': '', 'done': True, 'full_response': full_response}
        
    except Exception as e:
        logger.error(f"Error in empathetic streaming: {e}")
        fallback_response = "I hear you and I'm here to help. Would you like me to share some coping strategies?"
        yield {'content': '', 'done': True, 'full_response': fallback_response}

def _stream_strategy_response_real(model, tokenizer, user_message, concern_type="general", conversation_history=None):
    """Real-time streaming strategy response using model.py streaming capabilities."""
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
        context_info_str = ""
        if conversation_history and len(conversation_history) > 0:
            recent_context = conversation_history[-2:]  # Last 2 exchanges for strategies
            context_parts = []
            for user_msg, bot_msg in recent_context:
                context_parts.append(f"User: {user_msg}")
                context_parts.append(f"Assistant: {bot_msg}")
            context_info_str = "\n".join(context_parts) + "\n\n"

        strategy_prompt = f"""<|system|>
You are Dr. Sarah, an expert mental health counselor specializing in college students. You understand the specific challenges of {context} in the college environment. Provide 2-3 personalized, evidence-based strategies that are practical and immediately actionable for college students. Show understanding of their unique circumstances and constraints. Be warm, professional, and conversational. Always end with proper punctuation and ask which strategy resonates most with them.

Conversation context:
{context_info_str}<|end|>

<|user|>
{user_message}
<|end|>

<|assistant|>"""

        # Tokenize input
        inputs = tokenizer(strategy_prompt, return_tensors="pt", truncation=True, max_length=512)
        
        if torch.cuda.is_available():
            inputs = inputs.to("cuda")
        
        # Generate strategies with streaming using model.py parameters
        from model import _token_budget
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

        # Use TextIteratorStreamer for real-time streaming
        streamer = TextIteratorStreamer(tokenizer, skip_special_tokens=True, skip_prompt=True)
        kwargs = dict(
            input_ids=inputs.input_ids,
            attention_mask=inputs.attention_mask,
            streamer=streamer,
            **gen_kwargs,
        )

        thread = threading.Thread(target=model.generate, kwargs=kwargs)
        thread.start()

        collected_parts = []
        
        try:
            for piece in streamer:
                collected_parts.append(piece)
                # Yield each token piece immediately
                yield {'content': piece, 'done': False}
        finally:
            thread.join()
        
        # Return the full collected response
        full_response = "".join(collected_parts).strip()
        
        # Clean up response
        for token in ["<|system|>", "<|user|>", "<|assistant|>", "<|end|>"]:
            full_response = full_response.replace(token, "").strip()
        
        # Ensure response ends with complete sentence
        if full_response and not full_response.endswith(('.', '!', '?')):
            sentences = full_response.split('.')
            if len(sentences) > 1:
                full_response = '.'.join(sentences[:-1]) + '.'
            else:
                full_response = full_response.rstrip() + '.'
        
        yield {'content': '', 'done': True, 'full_response': full_response}
        
    except Exception as e:
        logger.error(f"Error in strategy streaming: {e}")
        fallback_response = "Here are some helpful strategies: practice mindfulness, use breathing exercises, and don't hesitate to seek professional support when needed."
        yield {'content': '', 'done': True, 'full_response': fallback_response}


@app.route('/api/voice/status', methods=['GET'])
def voice_status():
    """Check if voice service is available."""
    return jsonify({
        'available': False,
        'message': 'Voice service not implemented'
    })

@app.route('/api/clear', methods=['POST'])
def clear_conversation():
    """Clear conversation history for a user."""
    try:
        data = request.get_json()
        user_id = data.get('user_id', 'anonymous')
        
        if user_id in conversation_history:
            del conversation_history[user_id]
        
        # Clear GPU memory
        clear_gpu_memory()
        
        return jsonify({
            'message': 'Conversation cleared',
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        logger.error(f"Clear conversation error: {e}")
        return jsonify({'error': 'Failed to clear conversation'}), 500

@app.route('/api/status', methods=['GET'])
def get_status():
    """Get system status."""
    import torch
    
    status = {
        'model_loaded': model is not None,
        'cuda_available': torch.cuda.is_available(),
        'active_conversations': len(conversation_history),
        'timestamp': datetime.now().isoformat()
    }
    
    if torch.cuda.is_available():
        status['gpu_memory'] = {
            'allocated_gb': torch.cuda.memory_allocated(0) / 1024**3,
            'cached_gb': torch.cuda.memory_reserved(0) / 1024**3,
            'total_gb': torch.cuda.get_device_properties(0).total_memory / 1024**3
        }
    
    return jsonify(status)

if __name__ == '__main__':
    print("🚀 Starting Dr. Sarah AI Enhanced API Server...")
    
    # Initialize model
    if initialize_model():
        print("✅ Model loaded successfully!")
        print("🌐 Starting Flask server...")
        app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
    else:
        print("❌ Failed to initialize model. Exiting...")
        exit(1)
