// Global variables
let chatHistory = [];
let isTyping = false;
let voiceEnabled = true;
let currentAudio = null;
let voiceServiceAvailable = false;

// DOM elements
const chatMessages = document.getElementById('chatMessages');
const messageInput = document.getElementById('messageInput');
const sendButton = document.getElementById('sendButton');
const typingIndicator = document.getElementById('typingIndicator');
const charCount = document.getElementById('charCount');
const quickActions = document.getElementById('quickActions');
const emergencyModal = document.getElementById('emergencyModal');

// Voice elements
const voiceToggle = document.getElementById('voiceToggle');
const voiceIcon = document.getElementById('voiceIcon');
const voiceText = document.getElementById('voiceText');
const voiceControls = document.getElementById('voiceControls');
const playVoice = document.getElementById('playVoice');
const pauseVoice = document.getElementById('pauseVoice');
const stopVoice = document.getElementById('stopVoice');
const voiceProgressBar = document.getElementById('voiceProgressBar');
const voiceTime = document.getElementById('voiceTime');

// Control buttons elements
const clearChat = document.getElementById('clearChat');

// Initialize the app
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

// Helper functions
function generateUserId() {
    return 'user_' + Math.random().toString(36).substr(2, 9) + '_' + Date.now();
}

function formatMessage(content) {
    // Convert line breaks to HTML and format structured content
    return content
        .replace(/\n/g, '<br>')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>') // Bold text
        .replace(/\*(.*?)\*/g, '<em>$1</em>') // Italic text
        .replace(/(\d+)\.\s\*\*(.*?)\*\*/g, '<div class="strategy-item"><strong>$1. $2</strong></div>') // Strategy items
        .replace(/•\s/g, '<li>') // Bullet points
        .replace(/^\d+\.\s/gm, '<div class="numbered-item">'); // Numbered items
}

function addStreamingMessage(role, messageType) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;
    if (messageType) {
        messageDiv.classList.add(`message-${messageType}`);
    }
    
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    
    if (role === 'user') {
        avatar.innerHTML = '<i class="fas fa-user"></i>';
    } else {
        if (messageType === 'crisis') {
            avatar.innerHTML = '<i class="fas fa-exclamation-triangle"></i>';
        } else if (messageType === 'strategy') {
            avatar.innerHTML = '<i class="fas fa-lightbulb"></i>';
        } else {
            avatar.innerHTML = '<i class="fas fa-user-md"></i>';
        }
    }
    
    const messageContent = document.createElement('div');
    messageContent.className = 'message-content';
    messageContent.innerHTML = '<span class="streaming-cursor">|</span>';
    
    const messageTime = document.createElement('div');
    messageTime.className = 'message-time';
    messageTime.textContent = new Date().toLocaleTimeString([], { 
        hour: '2-digit', 
        minute: '2-digit' 
    });
    
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(messageContent);
    messageDiv.appendChild(messageTime);
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    return messageContent;
}

function updateStreamingMessage(messageElement, content, messageType) {
    console.log('Updating streaming message:', content);
    const formattedContent = formatMessage(content);
    messageElement.innerHTML = formattedContent + '<span class="streaming-cursor">|</span>';
    
    // Update message type styling if needed
    const messageDiv = messageElement.parentElement;
    messageDiv.className = `message assistant message-${messageType}`;
    
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function finalizeStreamingMessage(messageElement, content, messageType) {
    const formattedContent = formatMessage(content);
    messageElement.innerHTML = formattedContent;
    
    // Remove streaming cursor
    const cursor = messageElement.querySelector('.streaming-cursor');
    if (cursor) {
        cursor.remove();
    }
    
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function initializeApp() {
    // Set up event listeners
    messageInput.addEventListener('input', handleInputChange);
    messageInput.addEventListener('keydown', handleKeyDown);
    sendButton.addEventListener('click', sendMessage);
    
    // Quick action buttons
    document.querySelectorAll('.quick-action').forEach(button => {
        button.addEventListener('click', function() {
            const message = this.getAttribute('data-message');
            messageInput.value = message;
            handleInputChange();
            sendMessage();
        });
    });
    
    // Auto-resize textarea
    messageInput.addEventListener('input', autoResizeTextarea);
    
    // Voice controls
    setupVoiceControls();
    
    // Check voice service availability
    checkVoiceService();
    
    // Focus on input
    messageInput.focus();
}

function handleInputChange() {
    const message = messageInput.value.trim();
    const length = messageInput.value.length;
    
    // Update character count
    charCount.textContent = `${length}/1000`;
    
    // Enable/disable send button
    sendButton.disabled = !message || isTyping;
    
    // Check for crisis keywords and show warning
    const isCrisisDetected = checkForCrisis(message);
    if (isCrisisDetected) {
        // Add visual warning to input
        messageInput.style.border = '3px solid #ff4444';
        messageInput.style.boxShadow = '0 0 10px rgba(255, 68, 68, 0.3)';
        
        // Show emergency modal after a short delay to avoid spam
        setTimeout(() => {
            showEmergencyModal();
        }, 500);
    } else {
        // Reset input styling
        messageInput.style.border = '';
        messageInput.style.boxShadow = '';
    }
}

function handleKeyDown(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        if (!sendButton.disabled) {
            sendMessage();
        }
    }
}

function autoResizeTextarea() {
    messageInput.style.height = 'auto';
    messageInput.style.height = Math.min(messageInput.scrollHeight, 120) + 'px';
}

function checkForCrisis(message) {
    // Comprehensive crisis keywords matching the backend
    const crisisKeywords = [
        // Self-harm keywords
        'suicide', 'kill myself', 'end it all', 'not worth living',
        'hurt myself', 'self harm', 'cutting', 'overdose', 'want to die',
        'no point living', 'better off dead', 'can\'t go on', 'give up',
        
        // Violence keywords
        'harm others', 'hurt others', 'kill others', 'violence', 'attack',
        'bomb', 'weapon', 'gun', 'knife', 'threaten', 'threat', 'dangerous',
        
        // Emergency keywords
        'unsafe', 'emergency', 'crisis', 'urgent help', 'immediate danger',
        'breaking down', 'losing control', 'can\'t cope'
    ];
    
    const messageLower = message.toLowerCase();
    return crisisKeywords.some(keyword => messageLower.includes(keyword));
}

function showEmergencyModal() {
    emergencyModal.classList.add('show');
}

function closeEmergencyModal() {
    emergencyModal.classList.remove('show');
}

async function sendMessage() {
    const message = messageInput.value.trim();
    if (!message || isTyping) return;
    
    // Check for crisis content before sending
    if (checkForCrisis(message)) {
        // Show emergency modal immediately
        showEmergencyModal();
        
        // Still send the message to get crisis response from backend
        // but show the modal to provide immediate help resources
    }
    
    // Add user message to chat
    addMessageToChat('user', message);
    
    // Clear input
    messageInput.value = '';
    messageInput.style.height = 'auto';
    handleInputChange();
    
    // Hide quick actions after first message
    if (chatHistory.length === 0) {
        quickActions.style.display = 'none';
    }
    
    // Show typing indicator
    showTypingIndicator();
    
    try {
        // Generate a user ID for session management
        const userId = localStorage.getItem('dr_sarah_user_id') || generateUserId();
        localStorage.setItem('dr_sarah_user_id', userId);
        
        // Send message to enhanced backend with streaming
        const response = await fetch('/api/chat/stream', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: message,
                user_id: userId
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        // Handle streaming response
        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let fullResponse = '';
        let responseType = 'empathy';
        let isComplete = false;
        
        // Create message element for streaming
        console.log('Creating streaming message element...');
        const messageElement = addStreamingMessage('assistant', responseType);
        console.log('Streaming message element created:', messageElement);
        
        try {
            while (true) {
                const { done, value } = await reader.read();
                if (done) break;
                
                const chunk = decoder.decode(value);
                const lines = chunk.split('\n');
                
                for (const line of lines) {
                    if (line.startsWith('data: ')) {
                        try {
                            const data = JSON.parse(line.slice(6));
                            console.log('Received streaming data:', data); // Debug log
                            
                            if (data.type === 'crisis') {
                                responseType = 'crisis';
                                fullResponse = data.content;
                                updateStreamingMessage(messageElement, fullResponse, responseType);
                                showEmergencyModal();
                                isComplete = true;
                            } else if (data.content) {
                                fullResponse += data.content;
                                updateStreamingMessage(messageElement, fullResponse, responseType);
                            }
                            
                            if (data.done) {
                                console.log('Stream completed, full response:', fullResponse); // Debug log
                                isComplete = true;
                                break;
                            }
                        } catch (e) {
                            console.error('Error parsing streaming data:', e, 'Raw line:', line);
                        }
                    }
                }
                
                if (isComplete) break;
            }
        } finally {
            reader.releaseLock();
        }
        
        // Hide typing indicator
        hideTypingIndicator();
        
        // Finalize the message
        finalizeStreamingMessage(messageElement, fullResponse, responseType);
        
        // Convert response to speech and play
        if (voiceEnabled && voiceServiceAvailable) {
            console.log("Voice enabled, starting TTS conversion...");
            
            convertTextToSpeech(fullResponse).then(audioUrl => {
                if (audioUrl) {
                    console.log("Audio URL created successfully:", audioUrl);
                    playAudio(audioUrl);
                } else {
                    console.log("TTS conversion failed");
                }
            }).catch(error => {
                console.error("TTS conversion error:", error);
            });
        } else {
            console.log("Voice disabled or unavailable");
        }
        
        // Update chat history (simplified since backend manages conversation state)
        chatHistory.push({ role: 'user', content: message });
        chatHistory.push({ role: 'assistant', content: fullResponse, type: responseType });
        
        // Keep only last 10 messages for local reference
        if (chatHistory.length > 10) {
            chatHistory = chatHistory.slice(-10);
        }
        
    } catch (error) {
        console.error('Error sending message:', error);
        hideTypingIndicator();
        
        // Show a more helpful error message
        addMessageToChat('assistant', 
            'I encountered a technical issue. Please try sending your message again, and I\'ll do my best to help you.');
    }
}

function addMessageToChat(role, content, messageType = null) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;
    
    // Add special styling for different message types
    if (messageType) {
        messageDiv.classList.add(`message-${messageType}`);
    }
    
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    
    if (role === 'user') {
        avatar.innerHTML = '<i class="fas fa-user"></i>';
    } else {
        // Different icons for different response types
        if (messageType === 'crisis') {
            avatar.innerHTML = '<i class="fas fa-exclamation-triangle"></i>';
        } else if (messageType === 'strategy') {
            avatar.innerHTML = '<i class="fas fa-lightbulb"></i>';
        } else {
            avatar.innerHTML = '<i class="fas fa-user-md"></i>';
        }
    }
    
    const messageContent = document.createElement('div');
    messageContent.className = 'message-content';
    
    // Format content with proper line breaks and structure
    messageContent.innerHTML = formatMessage(content);
    
    const messageTime = document.createElement('div');
    messageTime.className = 'message-time';
    messageTime.textContent = new Date().toLocaleTimeString([], { 
        hour: '2-digit', 
        minute: '2-digit' 
    });
    
    messageContent.appendChild(messageTime);
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(messageContent);
    
    // Remove welcome message if it exists
    const welcomeMessage = document.querySelector('.welcome-message');
    if (welcomeMessage && role === 'user') {
        welcomeMessage.remove();
    }
    
    chatMessages.appendChild(messageDiv);
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function showTypingIndicator() {
    isTyping = true;
    typingIndicator.classList.add('show');
    sendButton.disabled = true;
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function hideTypingIndicator() {
    isTyping = false;
    typingIndicator.classList.remove('show');
    handleInputChange(); // This will re-enable send button if there's text
}

// Clear chat functionality with enhanced feedback
document.getElementById('clearChat').addEventListener('click', function() {
    if (confirm('Are you sure you want to clear the chat history?')) {
        // Show loading feedback
        showButtonFeedback(clearChat, 'loading', 'Clearing chat...');
        
        // Clear chat history and messages
        chatHistory = [];
        chatMessages.innerHTML = `
            <div class="welcome-message">
                <div class="welcome-content">
                    <div class="welcome-avatar">
                        <i class="fas fa-user-md"></i>
                    </div>
                    <div class="welcome-text">
                        <h3>Welcome back! I'm Dr. Sarah</h3>
                        <p>I'm here to support you with your mental health journey. Whether you're dealing with anxiety, stress, depression, or just need someone to talk to, I'm here to listen and help.</p>
                        <div class="welcome-features">
                            <div class="feature">
                                <i class="fas fa-shield-alt"></i>
                                <span>Confidential & Secure</span>
                            </div>
                            <div class="feature">
                                <i class="fas fa-brain"></i>
                                <span>AI-Powered by Microsoft Phi-2</span>
                            </div>
                            <div class="feature">
                                <i class="fas fa-heart"></i>
                                <span>Empathetic & Supportive</span>
                            </div>
                        </div>
                        <p class="welcome-note">How are you feeling today? I'm here to listen.</p>
                    </div>
                </div>
            </div>
        `;
        quickActions.style.display = 'flex';
        messageInput.focus();
        
        // Stop any playing audio
        if (currentAudio) {
            stopCurrentAudio();
        }
        
        // Show success feedback
        setTimeout(() => {
            showButtonFeedback(clearChat, 'success', 'Chat cleared!');
            setTimeout(() => {
                resetButtonFeedback(clearChat);
            }, 1500);
        }, 500);
    }
});

// Handle window resize
window.addEventListener('resize', function() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
});

// Handle page visibility change (for mobile)
document.addEventListener('visibilitychange', function() {
    if (!document.hidden) {
        messageInput.focus();
    }
});

// Add some helpful keyboard shortcuts
document.addEventListener('keydown', function(event) {
    // Ctrl/Cmd + K to focus input
    if ((event.ctrlKey || event.metaKey) && event.key === 'k') {
        event.preventDefault();
        messageInput.focus();
    }
    
    // Escape to close modal
    if (event.key === 'Escape') {
        closeEmergencyModal();
    }
});

// Add smooth scrolling behavior
document.documentElement.style.scrollBehavior = 'smooth';

// Add loading state management
let isLoading = false;

function setLoadingState(loading) {
    isLoading = loading;
    sendButton.disabled = loading || !messageInput.value.trim();
    
    if (loading) {
        sendButton.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
    } else {
        sendButton.innerHTML = '<i class="fas fa-paper-plane"></i>';
    }
}

// Add message formatting for better readability
function formatMessage(content) {
    // Convert line breaks to <br> tags
    return content.replace(/\n/g, '<br>');
}

// Add copy message functionality
function addCopyButton(messageElement) {
    const copyButton = document.createElement('button');
    copyButton.className = 'copy-button';
    copyButton.innerHTML = '<i class="fas fa-copy"></i>';
    copyButton.title = 'Copy message';
    
    copyButton.addEventListener('click', function() {
        const messageContent = messageElement.querySelector('.message-content').textContent;
        navigator.clipboard.writeText(messageContent).then(() => {
            copyButton.innerHTML = '<i class="fas fa-check"></i>';
            setTimeout(() => {
                copyButton.innerHTML = '<i class="fas fa-copy"></i>';
            }, 2000);
        });
    });
    
    messageElement.appendChild(copyButton);
}

// Add message reactions (like/dislike)
function addReactionButtons(messageElement) {
    const reactions = document.createElement('div');
    reactions.className = 'message-reactions';
    
    const likeButton = document.createElement('button');
    likeButton.className = 'reaction-button like';
    likeButton.innerHTML = '<i class="fas fa-thumbs-up"></i>';
    likeButton.title = 'Helpful';
    
    const dislikeButton = document.createElement('button');
    dislikeButton.className = 'reaction-button dislike';
    dislikeButton.innerHTML = '<i class="fas fa-thumbs-down"></i>';
    dislikeButton.title = 'Not helpful';
    
    reactions.appendChild(likeButton);
    reactions.appendChild(dislikeButton);
    
    messageElement.appendChild(reactions);
}

// Enhanced message display with formatting
function addMessageToChatEnhanced(role, content) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;
    
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    
    if (role === 'user') {
        avatar.innerHTML = '<i class="fas fa-user"></i>';
    } else {
        avatar.innerHTML = '<i class="fas fa-user-md"></i>';
    }
    
    const messageContent = document.createElement('div');
    messageContent.className = 'message-content';
    
    // Format the content with line breaks
    messageContent.innerHTML = formatMessage(content);
    
    const messageTime = document.createElement('div');
    messageTime.className = 'message-time';
    messageTime.textContent = new Date().toLocaleTimeString([], { 
        hour: '2-digit', 
        minute: '2-digit' 
    });
    
    messageContent.appendChild(messageTime);
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(messageContent);
    
    // Add reaction buttons for assistant messages
    if (role === 'assistant') {
        addReactionButtons(messageDiv);
    }
    
    // Remove welcome message if it exists
    const welcomeMessage = document.querySelector('.welcome-message');
    if (welcomeMessage && role === 'user') {
        welcomeMessage.remove();
    }
    
    chatMessages.appendChild(messageDiv);
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Voice Functions
function setupVoiceControls() {
    // Voice toggle button
    voiceToggle.addEventListener('click', toggleVoice);
    
    // Voice player controls
    playVoice.addEventListener('click', playCurrentAudio);
    pauseVoice.addEventListener('click', pauseCurrentAudio);
    stopVoice.addEventListener('click', stopCurrentAudio);
}

function checkVoiceService() {
    fetch('/api/voice/status')
        .then(response => response.json())
        .then(data => {
            voiceServiceAvailable = data.enabled;
            updateVoiceToggle();
        })
        .catch(error => {
            console.error('Error checking voice service:', error);
            voiceServiceAvailable = false;
            updateVoiceToggle();
        });
}

function updateVoiceToggle() {
    if (!voiceServiceAvailable) {
        voiceToggle.classList.add('disabled');
        voiceToggle.disabled = true;
        voiceText.textContent = 'Voice Unavailable';
        voiceIcon.className = 'fas fa-volume-mute';
    } else {
        voiceToggle.disabled = false;
        if (voiceEnabled) {
            voiceText.textContent = 'Voice On';
            voiceIcon.className = 'fas fa-volume-up';
        } else {
            voiceText.textContent = 'Voice Off';
            voiceIcon.className = 'fas fa-volume-mute';
        }
    }
}

function toggleVoice() {
    if (!voiceServiceAvailable) {
        showButtonFeedback(voiceToggle, 'error', 'Voice unavailable');
        setTimeout(() => resetButtonFeedback(voiceToggle), 1500);
        return;
    }
    
    voiceEnabled = !voiceEnabled;
    updateVoiceToggle();
    
    // Show feedback
    if (voiceEnabled) {
        showButtonFeedback(voiceToggle, 'success', 'Voice enabled');
    } else {
        showButtonFeedback(voiceToggle, 'success', 'Voice disabled');
        // Stop current audio if turning off voice
        if (currentAudio) {
            stopCurrentAudio();
        }
    }
    
    // Reset button after 1.5 seconds
    setTimeout(() => {
        resetButtonFeedback(voiceToggle);
    }, 1500);
}

async function convertTextToSpeech(text) {
    if (!voiceEnabled || !voiceServiceAvailable) return null;
    
    try {
        console.log("Converting text to speech:", text.substring(0, 50) + "...");
        
        const response = await fetch('/api/voice/tts', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ text: text })
        });
        
        console.log("TTS response status:", response.status);
        
        if (response.ok) {
            const data = await response.json();
            console.log("TTS response data:", data);
            
            if (data.success) {
                console.log("TTS successful, converting audio data...");
                
                // Convert base64 to blob
                const audioData = atob(data.audio_data);
                const audioArray = new Uint8Array(audioData.length);
                for (let i = 0; i < audioData.length; i++) {
                    audioArray[i] = audioData.charCodeAt(i);
                }
                const audioBlob = new Blob([audioArray], { type: 'audio/mpeg' });
                const audioUrl = URL.createObjectURL(audioBlob);
                
                console.log("Audio blob created:", audioBlob.size, "bytes");
                console.log("Audio URL created:", audioUrl);
                
                return audioUrl;
            } else {
                console.log("TTS failed:", data.error);
                return null;
            }
        } else {
            console.log("TTS request failed:", response.status);
            return null;
        }
    } catch (error) {
        console.error('Error converting text to speech:', error);
        return null;
    }
}

function playAudio(audioUrl) {
    if (!voiceEnabled || !voiceServiceAvailable) {
        console.log("Voice disabled or unavailable");
        return;
    }
    
    console.log("Playing audio:", audioUrl);
    
    // Stop current audio if playing
    if (currentAudio) {
        stopCurrentAudio();
    }
    
    currentAudio = new Audio(audioUrl);
    
    // Set up event listeners
    currentAudio.addEventListener('loadstart', () => {
        console.log("Audio loading started");
        voiceControls.style.display = 'block';
        playVoice.disabled = true;
    });
    
    currentAudio.addEventListener('canplay', () => {
        console.log("Audio can play");
        playVoice.disabled = false;
    });
    
    currentAudio.addEventListener('loadeddata', () => {
        console.log("Audio data loaded");
    });
    
    currentAudio.addEventListener('timeupdate', updateProgress);
    currentAudio.addEventListener('ended', () => {
        console.log("Audio playback ended");
        stopCurrentAudio();
    });
    
    currentAudio.addEventListener('error', (e) => {
        console.error('Audio playback error:', e);
        console.error('Audio error details:', currentAudio.error);
        stopCurrentAudio();
    });
    
    // Play the audio
    currentAudio.play().then(() => {
        console.log("Audio playback started successfully");
    }).catch(error => {
        console.error('Error playing audio:', error);
        console.error('Audio error details:', currentAudio.error);
        stopCurrentAudio();
    });
}

function playCurrentAudio() {
    if (currentAudio && currentAudio.paused) {
        currentAudio.play();
    }
}

function pauseCurrentAudio() {
    if (currentAudio && !currentAudio.paused) {
        currentAudio.pause();
    }
}

function stopCurrentAudio() {
    if (currentAudio) {
        currentAudio.pause();
        currentAudio.currentTime = 0;
        currentAudio = null;
        voiceControls.style.display = 'none';
        voiceProgressBar.style.width = '0%';
        voiceTime.textContent = '0:00';
    }
}

function updateProgress() {
    if (currentAudio) {
        const progress = (currentAudio.currentTime / currentAudio.duration) * 100;
        voiceProgressBar.style.width = progress + '%';
        
        const minutes = Math.floor(currentAudio.currentTime / 60);
        const seconds = Math.floor(currentAudio.currentTime % 60);
        voiceTime.textContent = `${minutes}:${seconds.toString().padStart(2, '0')}`;
    }
}


// Enhanced button feedback functions
function showButtonFeedback(button, type, message) {
    // Remove existing feedback classes
    button.classList.remove('loading', 'success', 'error');
    
    // Add new feedback class
    if (type === 'loading') {
        button.classList.add('loading');
        button.disabled = true;
    } else if (type === 'success') {
        button.classList.add('success');
    } else if (type === 'error') {
        button.classList.add('error');
    }
    
    // Show tooltip or update button text temporarily
    const originalText = button.querySelector('span').textContent;
    button.querySelector('span').textContent = message;
    
    // Store original text for restoration
    button.dataset.originalText = originalText;
}

function resetButtonFeedback(button) {
    button.classList.remove('loading', 'success', 'error');
    button.disabled = false;
    
    if (button.dataset.originalText) {
        button.querySelector('span').textContent = button.dataset.originalText;
        delete button.dataset.originalText;
    }
}




// Export functions for potential use by other scripts
window.ChatApp = {
    sendMessage,
    addMessageToChat: addMessageToChatEnhanced,
    clearChat: () => document.getElementById('clearChat').click(),
    showEmergencyModal,
    closeEmergencyModal,
    toggleVoice,
    convertTextToSpeech
};
