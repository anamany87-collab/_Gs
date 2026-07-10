/**
 * WhatsApp-style Chat Interface JavaScript
 * File: gs_messages/js/chat_list.js
 * 
 * Features:
 * - Auto-scroll to latest message
 * - AJAX message sending (no page reload)
 * - Active chat highlighting
 * - Enter key to send
 * - Input focus on load
 * - Update sidebar preview after sending
 * - Basic error handling with fallback to normal form submit
 */

document.addEventListener('DOMContentLoaded', function () {
    const messagesContainer = document.querySelector('.wa-messages');
    const composerForm = document.querySelector('.wa-composer form');
    const messageInput = composerForm ? composerForm.querySelector('input, textarea') : null;
    const chatItems = document.querySelectorAll('.wa-chat-item');
    const sendButton = composerForm ? composerForm.querySelector('.wa-send') : null;

    // ============================================
    // 1. AUTO-SCROLL TO BOTTOM OF MESSAGES
    // ============================================
    function scrollToBottom(smooth = true) {
        if (!messagesContainer) return;
        
        if (smooth) {
            messagesContainer.scrollTo({
                top: messagesContainer.scrollHeight,
                behavior: 'smooth'
            });
        } else {
            messagesContainer.scrollTop = messagesContainer.scrollHeight;
        }
    }

    // Scroll to bottom immediately on page load
    if (messagesContainer) {
        // Use setTimeout to ensure images/avatars are loaded
        setTimeout(() => {
            scrollToBottom(false);
        }, 100);
    }

    // ============================================
    // 2. HIGHLIGHT ACTIVE CHAT IN SIDEBAR
    // ============================================
    function highlightActiveChat() {
        const currentPath = window.location.pathname;
        
        chatItems.forEach(item => {
            const href = item.getAttribute('href');
            
            // Remove previous active state
            item.classList.remove('active');
            
            // Check if this is the current conversation
            if (href && currentPath.includes(href.split('/').pop())) {
                item.classList.add('active');
            }
        });
    }

    highlightActiveChat();

    // Add click handler for better UX (visual feedback)
    chatItems.forEach(item => {
        item.addEventListener('click', function () {
            // Remove active from all
            chatItems.forEach(i => i.classList.remove('active'));
            // Add to clicked
            this.classList.add('active');
        });
    });

    // ============================================
    // 3. AJAX MESSAGE SENDING (Recommended)
    // ============================================
    if (composerForm) {
        composerForm.addEventListener('submit', function (e) {
            e.preventDefault();

            const content = messageInput ? messageInput.value.trim() : '';
            
            // Don't send empty messages
            if (!content) {
                return;
            }

            const formData = new FormData(composerForm);
            const originalButtonText = sendButton ? sendButton.innerHTML : '';

            // Disable button while sending
            if (sendButton) {
                sendButton.disabled = true;
                sendButton.innerHTML = '⏳';
            }

            fetch(window.location.href, {
                method: 'POST',
                body: formData,
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-CSRFToken': getCookie('csrftoken')  // Important for Django
                }
            })
            .then(response => {
                if (!response.ok) {
                    throw new Error('Network response was not ok');
                }
                return response.json();
            })
            .then(data => {
                if (data.success && data.message) {
                    // Append the new message to the chat
                    appendOutgoingMessage(data.message);
                    
                    // Clear the input
                    if (messageInput) {
                        messageInput.value = '';
                        // Trigger input event in case of auto-resize
                        messageInput.dispatchEvent(new Event('input'));
                    }
                    
                    // Update the last message preview in the sidebar
                    updateSidebarPreview(data.message);
                    
                    // Scroll to the new message
                    scrollToBottom(true);
                } else {
                    // If backend didn't return proper JSON, fallback
                    console.warn('AJAX send failed, submitting normally...');
                    composerForm.submit();
                }
            })
            .catch(error => {
                console.error('Error sending message via AJAX:', error);
                // Fallback to traditional form submit (page reload)
                composerForm.submit();
            })
            .finally(() => {
                // Re-enable button
                if (sendButton) {
                    sendButton.disabled = false;
                    sendButton.innerHTML = originalButtonText || '➤';
                }
            });
        });

        // Allow sending with Enter key (Shift+Enter for new line if textarea)
        if (messageInput) {
            messageInput.addEventListener('keydown', function (e) {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    composerForm.dispatchEvent(new Event('submit', { bubbles: true }));
                }
            });

            // Auto-focus the input when page loads
            setTimeout(() => {
                messageInput.focus();
            }, 300);
        }
    }

    // ============================================
    // 4. HELPER FUNCTIONS
    // ============================================

    /**
     * Append a new outgoing message bubble to the chat
     */
    function appendOutgoingMessage(msg) {
        if (!messagesContainer) return;

        const bubble = document.createElement('div');
        bubble.className = 'wa-bubble wa-out';
        
        // Escape HTML and convert newlines
        const safeContent = escapeHtml(msg.content).replace(/\n/g, '<br>');
        
        bubble.innerHTML = `
            ${safeContent}
            <span class="wa-time">${msg.time || new Date().toLocaleTimeString('en-US', { 
                hour: '2-digit', 
                minute: '2-digit',
                hour12: false 
            })}</span>
        `;

        messagesContainer.appendChild(bubble);
    }

    /**
     * Update the last message preview in the sidebar for current chat
     */
    function updateSidebarPreview(msg) {
        // Try to find the active chat item in sidebar
        const activeChat = document.querySelector('.wa-chat-item.active');
        
        if (activeChat) {
            const previewEl = activeChat.querySelector('.wa-chat-preview');
            if (previewEl) {
                let previewText = msg.content;
                if (previewText.length > 45) {
                    previewText = previewText.substring(0, 45) + '...';
                }
                previewEl.textContent = previewText;
            }
        }
    }

    /**
     * Simple HTML escape to prevent XSS
     */
    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    /**
     * Get CSRF token from cookie (Django requirement)
     */
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    // ============================================
    // 5. OPTIONAL: Auto-resize textarea (if used)
    // ============================================
    if (messageInput && messageInput.tagName === 'TEXTAREA') {
        messageInput.addEventListener('input', function () {
            this.style.height = 'auto';
            this.style.height = Math.min(this.scrollHeight, 120) + 'px';
        });
    }

    // ============================================
    // 6. BONUS: Mark chat as "read" visually when opened
    // ============================================
    const currentChatItem = document.querySelector('.wa-chat-item.active');
    if (currentChatItem) {
        // You can add a "read" dot or remove unread badge here if you have one
        currentChatItem.classList.add('chat-read');
    }

    console.log('%c[gs_messages] Chat interface initialized successfully', 'color:#25D366');
});
