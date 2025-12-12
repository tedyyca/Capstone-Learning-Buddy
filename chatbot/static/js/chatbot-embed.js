// static/js/chatbot-embed.js
// Dicoding Learning Buddy - Embeddable Chatbot Widget (Dicoding Style)
// Usage: <script src="http://localhost:5000/static/js/chatbot-embed.js"></script>

(function() {
    'use strict';
    
    const CHATBOT_API_URL = 'http://localhost:5000/api';
    
    // Inject CSS
    const injectCSS = () => {
        const css = `
            /* Floating Button */
            #dicoding-chatbot-button {
                position: fixed;
                bottom: 30px;
                right: 30px;
                width: 70px;
                height: 70px;
                border-radius: 50%;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                box-shadow: 0 8px 24px rgba(102, 126, 234, 0.4);
                cursor: pointer;
                z-index: 9998;
                display: flex;
                align-items: center;
                justify-content: center;
                transition: transform 0.3s ease, box-shadow 0.3s ease;
            }
            
            #dicoding-chatbot-button:hover {
                transform: scale(1.05);
                box-shadow: 0 12px 32px rgba(102, 126, 234, 0.5);
            }
            
            #dicoding-chatbot-button svg {
                width: 35px;
                height: 35px;
            }
            
            /* Chatbot Container - Slide from Right */
            #dicoding-chatbot-container {
                position: fixed;
                bottom: 0;
                right: -450px;
                width: 420px;
                height: 650px;
                background: white;
                border-radius: 20px 0 0 20px;
                box-shadow: -4px 0 24px rgba(0,0,0,0.15);
                z-index: 9999;
                display: flex;
                flex-direction: column;
                overflow: hidden;
                transition: right 0.4s cubic-bezier(0.68, -0.55, 0.265, 1.55);
            }
            
            #dicoding-chatbot-container.show {
                right: 0;
            }
            
            /* Chatbot Header - Dicoding Style */
            .dicoding-chatbot-header {
                background: linear-gradient(135deg, #6C63FF 0%, #8B7FFF 100%);
                color: white;
                padding: 24px;
                display: flex;
                justify-content: space-between;
                align-items: center;
                box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            }
            
            .dicoding-chatbot-header-title {
                display: flex;
                align-items: center;
                gap: 12px;
            }
            
            .dicoding-bot-avatar {
                width: 45px;
                height: 45px;
                border-radius: 50%;
                background: white;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 24px;
            }
            
            .dicoding-chatbot-title-text h3 {
                margin: 0;
                font-size: 18px;
                font-weight: 600;
            }
            
            .dicoding-chatbot-title-text p {
                margin: 2px 0 0 0;
                font-size: 12px;
                opacity: 0.9;
            }
            
            .dicoding-chatbot-close {
                background: rgba(255,255,255,0.2);
                border: none;
                color: white;
                font-size: 24px;
                cursor: pointer;
                padding: 0;
                width: 32px;
                height: 32px;
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                transition: background 0.3s ease;
            }
            
            .dicoding-chatbot-close:hover {
                background: rgba(255,255,255,0.3);
            }
            
            /* Chatbot Messages */
            .dicoding-chatbot-messages {
                flex: 1;
                overflow-y: auto;
                padding: 24px;
                background: #f8f9fa;
            }
            
            .dicoding-chatbot-messages::-webkit-scrollbar {
                width: 6px;
            }
            
            .dicoding-chatbot-messages::-webkit-scrollbar-track {
                background: transparent;
            }
            
            .dicoding-chatbot-messages::-webkit-scrollbar-thumb {
                background: #6C63FF;
                border-radius: 3px;
            }
            
            .dicoding-message {
                display: flex;
                margin-bottom: 20px;
                animation: slideIn 0.3s ease;
            }
            
            @keyframes slideIn {
                from { 
                    opacity: 0; 
                    transform: translateX(-10px); 
                }
                to { 
                    opacity: 1; 
                    transform: translateX(0); 
                }
            }
            
            .dicoding-message.bot {
                justify-content: flex-start;
            }
            
            .dicoding-message.user {
                justify-content: flex-end;
            }
            
            .dicoding-message-avatar {
                width: 36px;
                height: 36px;
                border-radius: 50%;
                background: linear-gradient(135deg, #6C63FF 0%, #8B7FFF 100%);
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 18px;
                flex-shrink: 0;
            }
            
            .dicoding-message.bot .dicoding-message-avatar {
                margin-right: 12px;
            }
            
            .dicoding-message.user .dicoding-message-avatar {
                margin-left: 12px;
                background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
            }
            
            .dicoding-message-content {
                max-width: 75%;
            }
            
            .dicoding-message-bubble {
                padding: 14px 18px;
                border-radius: 16px;
                white-space: pre-line;
                line-height: 1.6;
                font-size: 14px;
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            }
            
            .dicoding-message.bot .dicoding-message-bubble {
                background: white;
                color: #333;
                box-shadow: 0 2px 8px rgba(0,0,0,0.08);
                border-bottom-left-radius: 4px;
            }
            
            .dicoding-message.user .dicoding-message-bubble {
                background: linear-gradient(135deg, #6C63FF 0%, #8B7FFF 100%);
                color: white;
                border-bottom-right-radius: 4px;
            }
            
            .dicoding-quick-replies {
                display: flex;
                flex-wrap: wrap;
                gap: 8px;
                margin-top: 12px;
            }
            
            .dicoding-quick-reply-btn {
                background: white;
                border: 2px solid #6C63FF;
                color: #6C63FF;
                padding: 10px 18px;
                border-radius: 20px;
                cursor: pointer;
                font-size: 13px;
                font-weight: 500;
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                transition: all 0.3s ease;
            }
            
            .dicoding-quick-reply-btn:hover {
                background: #6C63FF;
                color: white;
                transform: translateY(-2px);
                box-shadow: 0 4px 12px rgba(108, 99, 255, 0.3);
            }
            
            /* Chatbot Input - Dicoding Style */
            .dicoding-chatbot-input {
                padding: 20px 24px;
                background: white;
                border-top: 1px solid #e9ecef;
            }
            
            .dicoding-input-hint {
                font-size: 11px;
                color: #999;
                margin-bottom: 8px;
            }
            
            .dicoding-input-wrapper {
                display: flex;
                gap: 10px;
                align-items: center;
                background: #f8f9fa;
                border-radius: 24px;
                padding: 6px 8px 6px 20px;
                border: 2px solid transparent;
                transition: border-color 0.3s ease;
            }
            
            .dicoding-input-wrapper:focus-within {
                border-color: #6C63FF;
                background: white;
            }
            
            .dicoding-input-wrapper input {
                flex: 1;
                padding: 10px 0;
                border: none;
                background: transparent;
                font-size: 14px;
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                outline: none;
                color: #333;
            }
            
            .dicoding-input-wrapper input::placeholder {
                color: #adb5bd;
            }
            
            .dicoding-send-btn {
                background: linear-gradient(135deg, #6C63FF 0%, #8B7FFF 100%);
                color: white;
                border: none;
                width: 40px;
                height: 40px;
                border-radius: 50%;
                cursor: pointer;
                display: flex;
                align-items: center;
                justify-content: center;
                transition: transform 0.3s ease, box-shadow 0.3s ease;
                flex-shrink: 0;
            }
            
            .dicoding-send-btn:hover {
                transform: scale(1.05);
                box-shadow: 0 4px 12px rgba(108, 99, 255, 0.4);
            }
            
            .dicoding-send-btn svg {
                width: 20px;
                height: 20px;
            }
            
            /* Mobile Responsive */
            @media (max-width: 480px) {
                #dicoding-chatbot-container {
                    width: 100%;
                    height: 100%;
                    right: -100%;
                    border-radius: 0;
                }
                
                #dicoding-chatbot-container.show {
                    right: 0;
                }
                
                #dicoding-chatbot-button {
                    bottom: 20px;
                    right: 20px;
                    width: 60px;
                    height: 60px;
                }
            }
        `;
        
        const style = document.createElement('style');
        style.textContent = css;
        document.head.appendChild(style);
    };
    
    // Create HTML structure
    const createChatbotHTML = () => {
        const html = `
            <div id="dicoding-chatbot-button">
                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 3c1.66 0 3 1.34 3 3s-1.34 3-3 3-3-1.34-3-3 1.34-3 3-3zm0 14.2c-2.5 0-4.71-1.28-6-3.22.03-1.99 4-3.08 6-3.08 1.99 0 5.97 1.09 6 3.08-1.29 1.94-3.5 3.22-6 3.22z"/>
                </svg>
            </div>
            
            <div id="dicoding-chatbot-container">
                <div class="dicoding-chatbot-header">
                    <div class="dicoding-chatbot-header-title">
                        <div class="dicoding-bot-avatar">🤖</div>
                        <div class="dicoding-chatbot-title-text">
                            <h3>AI Buddy</h3>
                            <p>Learning Assistant</p>
                        </div>
                    </div>
                    <button class="dicoding-chatbot-close">×</button>
                </div>
                
                <div class="dicoding-chatbot-messages" id="dicoding-chatbot-messages"></div>
                
                <div class="dicoding-chatbot-input">
                    <div class="dicoding-input-hint">💡 Ketik nama kamu untuk mulai</div>
                    <div class="dicoding-input-wrapper">
                        <input type="text" id="dicoding-chatbot-input" placeholder="Tanya sesuatu...">
                        <button class="dicoding-send-btn" id="dicoding-send-btn">
                            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                <line x1="22" y1="2" x2="11" y2="13"></line>
                                <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
                            </svg>
                        </button>
                    </div>
                </div>
            </div>
        `;
        
        const container = document.createElement('div');
        container.innerHTML = html;
        document.body.appendChild(container);
    };
    
    // Chatbot Logic
    let sessionId = 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    
    const addMessage = (text, type, quickReplies = null) => {
        const messagesDiv = document.getElementById('dicoding-chatbot-messages');
        
        const messageDiv = document.createElement('div');
        messageDiv.className = `dicoding-message ${type}`;
        
        let html = '';
        
        if (type === 'bot') {
            html += '<div class="dicoding-message-avatar">🤖</div>';
        }
        
        html += `<div class="dicoding-message-content">
                    <div class="dicoding-message-bubble">${text}</div>`;
        
        if (quickReplies && quickReplies.length > 0) {
            html += '<div class="dicoding-quick-replies">';
            quickReplies.forEach(reply => {
                html += `<button class="dicoding-quick-reply-btn" onclick="window.DicodingChatbot.handleQuickReply('${reply.replace(/'/g, "\\'")}')">${reply}</button>`;
            });
            html += '</div>';
        }
        
        html += '</div>';
        
        if (type === 'user') {
            html += '<div class="dicoding-message-avatar">👤</div>';
        }
        
        messageDiv.innerHTML = html;
        
        messagesDiv.appendChild(messageDiv);
        messagesDiv.scrollTop = messagesDiv.scrollHeight;
    };
    
    const sendMessage = async (message) => {
        if (!message.trim()) return;
        
        addMessage(message, 'user');
        
        try {
            const response = await fetch(`${CHATBOT_API_URL}/chat`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    message: message,
                    session_id: sessionId
                })
            });
            
            const data = await response.json();
            
            setTimeout(() => {
                addMessage(data.response, 'bot', data.quick_replies);
            }, 500);
            
        } catch (error) {
            console.error('Chatbot Error:', error);
            addMessage('Maaf, terjadi kesalahan. Coba lagi ya! 😊', 'bot');
        }
    };
    
    // Initialize
    const init = () => {
        injectCSS();
        createChatbotHTML();
        
        const button = document.getElementById('dicoding-chatbot-button');
        const container = document.getElementById('dicoding-chatbot-container');
        const closeBtn = document.querySelector('.dicoding-chatbot-close');
        const input = document.getElementById('dicoding-chatbot-input');
        const sendBtn = document.getElementById('dicoding-send-btn');
        
        // Toggle chatbot
        button.addEventListener('click', () => {
            const isShowing = container.classList.contains('show');
            container.classList.toggle('show');
            if (!isShowing) {
                input.focus();
            }
        });
        
        closeBtn.addEventListener('click', () => {
            container.classList.remove('show');
        });
        
        // Send message
        sendBtn.addEventListener('click', () => {
            sendMessage(input.value);
            input.value = '';
        });
        
        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                sendMessage(input.value);
                input.value = '';
            }
        });
        
        // Welcome message
        setTimeout(() => {
            addMessage('Halo! Saya AI Learning Buddy. Butuh rekomendasi teman belajar atau materi? 😊', 'bot', ['Mulai', 'Info']);
        }, 800);
    };
    
    // Expose to global
    window.DicodingChatbot = {
        handleQuickReply: (reply) => {
            sendMessage(reply);
        }
    };
    
    // Auto-init when DOM ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();