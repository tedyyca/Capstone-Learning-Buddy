// chatbot.js - Standalone version for index.html

const chatMessages = document.getElementById('chatMessages');
const userInput = document.getElementById('userInput');
const sendButton = document.getElementById('sendButton');

let conversationHistory = [];
let sessionId = 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);

// Format markdown-like text to HTML
function formatMessage(text) {
    // Convert bold **text**
    text = text.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
    
    // Convert italic _text_
    text = text.replace(/_([^_]+)_/g, '<em>$1</em>');
    
    // Convert code blocks
    text = text.replace(/```(\w+)?\n([\s\S]*?)```/g, '<pre><code>$2</code></pre>');
    
    // Convert inline code
    text = text.replace(/`([^`]+)`/g, '<code>$1</code>');
    
    // Convert line breaks
    text = text.replace(/\n/g, '<br>');
    
    // Convert bullet points
    text = text.replace(/• /g, '&bull; ');
    
    return text;
}

// Add message to chat
function addMessage(content, isUser = false, quickReplies = null) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${isUser ? 'user' : 'bot'}`;
    
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = isUser ? '👤' : '🤖';
    
    const messageContent = document.createElement('div');
    messageContent.className = 'message-content';
    messageContent.innerHTML = formatMessage(content);
    
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(messageContent);
    
    // Remove typing indicator if exists
    const typingIndicator = document.querySelector('.typing-indicator');
    if (typingIndicator) {
        typingIndicator.parentElement.remove();
    }
    
    chatMessages.appendChild(messageDiv);
    
    // Add quick replies if available
    if (quickReplies && quickReplies.length > 0 && !isUser) {
        const repliesDiv = document.createElement('div');
        repliesDiv.className = 'quick-replies-container';
        repliesDiv.style.cssText = 'display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0 10px 52px;';
        
        quickReplies.forEach(reply => {
            const btn = document.createElement('button');
            btn.className = 'quick-reply-btn';
            btn.textContent = reply;
            btn.style.cssText = `
                padding: 8px 16px;
                background: white;
                border: 2px solid #0C1425;
                border-radius: 20px;
                color: #0C1425;
                cursor: pointer;
                font-size: 13px;
                transition: all 0.3s;
            `;
            btn.onmouseover = () => {
                btn.style.background = '#0C1425';
                btn.style.color = 'white';
            };
            btn.onmouseout = () => {
                btn.style.background = 'white';
                btn.style.color = '#0C1425';
            };
            btn.onclick = () => {
                repliesDiv.remove();
                sendQuickMessage(reply);
            };
            repliesDiv.appendChild(btn);
        });
        
        chatMessages.appendChild(repliesDiv);
    }
    
    scrollToBottom();
}

// Show typing indicator
function showTypingIndicator() {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message bot';
    
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = '🤖';
    
    const typingDiv = document.createElement('div');
    typingDiv.className = 'typing-indicator active';
    typingDiv.innerHTML = '<span></span><span></span><span></span>';
    
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(typingDiv);
    
    chatMessages.appendChild(messageDiv);
    scrollToBottom();
}

// Scroll to bottom of chat
function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Handle key press (Enter to send)
function handleKeyPress(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
}

// Send message to backend
async function sendMessage() {
    const message = userInput.value.trim();
    
    if (!message) return;
    
    // Add user message to chat
    addMessage(message, true);
    
    // Add to conversation history
    conversationHistory.push({
        role: 'user',
        content: message
    });
    
    // Clear input
    userInput.value = '';
    
    // Disable send button
    sendButton.disabled = true;
    
    // Show typing indicator
    showTypingIndicator();
    
    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                message: message,
                session_id: sessionId,
                history: conversationHistory
            })
        });
        
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        
        const data = await response.json();
        
        // Add bot response to chat with quick replies
        addMessage(data.response, false, data.quick_replies);
        
        // Add to conversation history
        conversationHistory.push({
            role: 'assistant',
            content: data.response
        });
        
    } catch (error) {
        console.error('Error:', error);
        addMessage('Maaf, terjadi kesalahan. Silakan coba lagi.', false);
    } finally {
        // Enable send button
        sendButton.disabled = false;
        userInput.focus();
    }
}

// Send quick message
function sendQuickMessage(message) {
    userInput.value = message;
    sendMessage();
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    userInput.focus();
    
    // Add welcome message
    setTimeout(() => {
        addMessage(
            '🤖 Halo! Saya **Learning Buddy**, asisten belajar AI-mu!\n\n' +
            'Saya bisa membantu:\n' +
            '• 📚 Rekomendasi roadmap belajar\n' +
            '• 🎯 Assessment skill level\n' +
            '• 📊 Tracking progress belajar\n' +
            '• 💡 Rekomendasi kelas Dicoding\n\n' +
            'Ketik **"mulai"** atau pilih opsi di bawah!',
            false,
            ['Mulai', 'Info', 'Lihat Semua Job Role']
        );
    }, 500);
});

// Auto-resize input on mobile
if (window.innerWidth <= 768) {
    userInput.addEventListener('input', function() {
        this.style.height = 'auto';
        this.style.height = (this.scrollHeight) + 'px';
    });
}