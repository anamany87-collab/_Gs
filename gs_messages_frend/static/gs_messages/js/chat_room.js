// chat_room.js - WhatsApp-style chat with all enhancements
// Location: static/gs_messages/js/chat_room.js

document.addEventListener('DOMContentLoaded', function () {
    const messagesContainer = document.getElementById('wa-messages');
    const composerForm = document.querySelector('.wa-composer form');
    const composer = document.querySelector('.wa-composer');

    if (!messagesContainer || !composerForm) return;

    // ============================================
    // EXISTING: Auto scroll + AJAX send (kept & improved)
    // ============================================
    function scrollToBottom(smooth = false) {
        messagesContainer.scrollTo({
            top: messagesContainer.scrollHeight,
            behavior: smooth ? 'smooth' : 'auto'
        });
    }

    setTimeout(() => scrollToBottom(false), 120);

     // Enhance existing + new bubbles with correct tick status
    function enhanceBubbles() {
        const bubbles = messagesContainer.querySelectorAll('.wa-bubble');
        bubbles.forEach(bubble => {
            if (!bubble.dataset.enhanced) {
                if (bubble.classList.contains('wa-out')) {
                    const isRead = bubble.dataset.read === 'true';
                    const status = isRead ? 'read' : 'delivered';   // ← key change
                    addReadReceipt(bubble, status);
                }
                addLongPressListener(bubble);
                bubble.dataset.enhanced = 'true';
            }
        });
    }
    enhanceBubbles();

    // ============================================
    // 1. EMOJI PICKER
    // ============================================
    function createEmojiPicker() {
        const picker = document.createElement('div');
        picker.className = 'emoji-picker';
        picker.style.cssText = `
            position: absolute; bottom: 60px; right: 10px; z-index: 1000;
            background: white; border: 1px solid #ddd; border-radius: 12px;
            padding: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            display: none; max-width: 260px; flex-wrap: wrap; gap: 4px;
        `;

        const emojis = ['😀','😃','😄','😁','😆','😅','😂','🤣','😊','😇','🙂','🙃','😉','😌','😍','🥰','😘','😗','😙','😚','😋','😛','😝','😜','🤪','🤨','🧐','🤓','😎','🤩','🥳','😏','😒','😞','😔','😟','😕','🙁','☹️','😣','😖','😫','😩','🥺','😢','😭','😤','😠','😡','🤬','🤯','😳','🥵','🥶','😱','😨','😰','😥','😓','🤗','🤔','🤭','🤫','🤥','😶','😐','😑','😬','🙄','😯','😦','😧','😮','😲','🥱','😴','🤤','😪','😵','🤐','🥴','🤢','🤮','🤧','😷','🤒','🤕','🤑','🤠','😈','👿','👹','👺','🤡','💩','👻','👽','👾','🤖','😺','😸','😹','😻','😼','😽','🙀','😿','😾'];

        emojis.forEach(emoji => {
            const span = document.createElement('span');
            span.textContent = emoji;
            span.style.cssText = 'font-size:22px; padding:6px; cursor:pointer; border-radius:6px;';
            span.onclick = () => {
                const input = composerForm.querySelector('[name="content"]');
                if (input) {
                    input.value += emoji;
                    input.focus();
                }
                picker.style.display = 'none';
            };
            picker.appendChild(span);
        });

        document.body.appendChild(picker);
        return picker;
    }

    const emojiPicker = createEmojiPicker();

    // Add emoji button to composer
    const emojiBtn = document.createElement('button');
    emojiBtn.type = 'button';
    emojiBtn.className = 'wa-emoji-btn';
    emojiBtn.innerHTML = '😊';
    emojiBtn.style.cssText = 'background:none; border:none; font-size:22px; cursor:pointer; padding:6px 10px;';
    emojiBtn.onclick = (e) => {
        e.preventDefault();
        emojiPicker.style.display = emojiPicker.style.display === 'flex' ? 'none' : 'flex';
        emojiPicker.style.flexWrap = 'wrap';
    };
    composerForm.insertBefore(emojiBtn, composerForm.querySelector('.wa-send'));

    // Close picker when clicking outside
    document.addEventListener('click', (e) => {
        if (!emojiPicker.contains(e.target) && e.target !== emojiBtn) {
            emojiPicker.style.display = 'none';
        }
    });

    // ============================================
    // 2. DRAG & DROP + FILE UPLOAD
    // ============================================
    const fileInput = document.createElement('input');
    fileInput.type = 'file';
    fileInput.accept = 'image/*,application/pdf,.doc,.docx';
    fileInput.style.display = 'none';
    composerForm.appendChild(fileInput);

    const fileBtn = document.createElement('button');
    fileBtn.type = 'button';
    fileBtn.className = 'wa-file-btn';
    fileBtn.innerHTML = '📎';
    fileBtn.style.cssText = 'background:none; border:none; font-size:20px; cursor:pointer; padding:6px 8px;';
    fileBtn.onclick = () => fileInput.click();
    composerForm.insertBefore(fileBtn, emojiBtn);

    let selectedFile = null;

    function showFilePreview(file) {
        const preview = document.createElement('div');
        preview.className = 'file-preview';
        preview.style.cssText = 'padding:6px 12px; background:#f0f2f5; border-radius:8px; margin:4px 0; display:flex; align-items:center; gap:8px;';

        if (file.type.startsWith('image/')) {
            const img = document.createElement('img');
            img.style.cssText = 'max-height:60px; border-radius:4px;';
            img.src = URL.createObjectURL(file);
            preview.appendChild(img);
        }

        const name = document.createElement('span');
        name.textContent = file.name;
        name.style.flex = '1';
        preview.appendChild(name);

        const remove = document.createElement('button');
        remove.textContent = '✕';
        remove.style.cssText = 'background:none; border:none; color:red; font-size:16px; cursor:pointer;';
        remove.onclick = () => {
            preview.remove();
            selectedFile = null;
        };
        preview.appendChild(remove);

        // Insert preview above the form
        const existing = composer.querySelector('.file-preview');
        if (existing) existing.remove();
        composer.insertBefore(preview, composerForm);
        selectedFile = file;
    }

    fileInput.onchange = () => {
        if (fileInput.files[0]) showFilePreview(fileInput.files[0]);
    };

    // Drag & drop on composer
    composer.addEventListener('dragover', e => {
        e.preventDefault();
        composer.style.background = '#e8f0fe';
    });
    composer.addEventListener('dragleave', () => composer.style.background = '');
    composer.addEventListener('drop', e => {
        e.preventDefault();
        composer.style.background = '';
        if (e.dataTransfer.files.length > 0) {
            showFilePreview(e.dataTransfer.files[0]);
        }
    });

    // ============================================
    // 3. LONG-PRESS MENU (Delete / React)
    // ============================================
    function addLongPressListener(bubble) {
        let pressTimer = null;

        const startPress = (e) => {
            pressTimer = setTimeout(() => {
                showContextMenu(bubble, e);
            }, 550);
        };

        const cancelPress = () => clearTimeout(pressTimer);

        bubble.addEventListener('touchstart', startPress, { passive: true });
        bubble.addEventListener('touchend', cancelPress);
        bubble.addEventListener('touchmove', cancelPress);
        bubble.addEventListener('mousedown', startPress);
        bubble.addEventListener('mouseup', cancelPress);
        bubble.addEventListener('mouseleave', cancelPress);
    }

    function showContextMenu(bubble, event) {
        // Remove existing menu
        document.querySelectorAll('.context-menu').forEach(el => el.remove());

        const menu = document.createElement('div');
        menu.className = 'context-menu';
        menu.style.cssText = `
            position:absolute; background:white; border:1px solid #ddd;
            border-radius:8px; box-shadow:0 4px 12px rgba(0,0,0,0.15);
            padding:4px 0; z-index:2000; min-width:140px;
        `;

        const isOwn = bubble.classList.contains('wa-out');

        const options = [
            { label: '👍 Like', action: () => reactToMessage(bubble, '👍') },
            { label: '❤️ Love', action: () => reactToMessage(bubble, '❤️') },
            { label: '😂 Laugh', action: () => reactToMessage(bubble, '😂') },
        ];

        if (isOwn) {
            options.push({ label: '🗑️ Delete', action: () => deleteMessage(bubble) });
        }

        options.forEach(opt => {
            const item = document.createElement('div');
            item.textContent = opt.label;
            item.style.cssText = 'padding:10px 16px; cursor:pointer; font-size:14px;';
            item.onmouseenter = () => item.style.background = '#f5f5f5';
            item.onmouseleave = () => item.style.background = '';
            item.onclick = () => {
                opt.action();
                menu.remove();
            };
            menu.appendChild(item);
        });

        document.body.appendChild(menu);

        const rect = bubble.getBoundingClientRect();
        menu.style.top = `${rect.top + window.scrollY - 10}px`;
        menu.style.left = `${rect.left + window.scrollX + 20}px`;

        // Close on outside click
        setTimeout(() => {
            document.addEventListener('click', () => menu.remove(), { once: true });
        }, 100);
    }

    function reactToMessage(bubble, emoji) {
        // Frontend only for now — add backend later
        const reaction = document.createElement('span');
        reaction.textContent = emoji;
        reaction.style.cssText = 'position:absolute; bottom:-8px; right:8px; font-size:14px;';
        bubble.style.position = 'relative';
        bubble.appendChild(reaction);

        // TODO: Send to backend via AJAX (POST /react/)
        console.log('%c[Chat] Reaction sent (frontend only):', 'color:#25D366', emoji);
    }

    function deleteMessage(bubble) {
        if (!confirm('Delete this message?')) return;

        bubble.style.transition = 'all 0.2s';
        bubble.style.opacity = '0';
        setTimeout(() => bubble.remove(), 200);

        // TODO: Send DELETE request to backend
        // fetch(`/messages/delete/${messageId}/`, { method: 'DELETE', headers: {'X-CSRFToken': ...} })
        console.log('%c[Chat] Delete requested (add backend endpoint)', 'color:orange');
    }

    // ============================================
    // 4. READ RECEIPTS (Blue ticks)
    // ============================================
    function addReadReceipt(bubble, status = 'sent') {
        // Prevent duplicates
        if (bubble.querySelector('.wa-ticks')) return;

        // Don't show ticks on incoming messages
        if (!bubble.classList.contains('wa-out')) return;

        const ticks = document.createElement('span');
        ticks.className = 'wa-ticks';
        ticks.style.cssText = `
            font-size:11px;
            margin-left:4px;
            font-weight:bold;
        `;

        switch (status) {
            case 'sent':
                ticks.innerHTML = '✓';
                ticks.style.color = '#8696a0';
                break;

            case 'delivered':
                ticks.innerHTML = '✓✓';
                ticks.style.color = '#8696a0';
                break;

            case 'read':
                ticks.innerHTML = '✓✓';
                ticks.style.color = '#25D366';
                break;

            default:
                ticks.innerHTML = '✓';
                ticks.style.color = '#8696a0';
        }

        const timeSpan = bubble.querySelector('.wa-time');

        if (timeSpan) {
            timeSpan.parentNode.insertBefore(ticks, timeSpan.nextSibling);
        } else {
            bubble.appendChild(ticks);
        }
    }

    // NEW: Update an existing receipt instead of creating another one
    function updateReadReceipt(bubble, status) {
        let ticks = bubble.querySelector('.wa-ticks');

        if (!ticks) {
            addReadReceipt(bubble, status);
            return;
        }

        switch (status) {
            case 'sent':
                ticks.innerHTML = '✓';
                ticks.style.color = '#8696a0';
                break;

            case 'delivered':
                ticks.innerHTML = '✓✓';
                ticks.style.color = '#8696a0';
                break;

            case 'read':
                ticks.innerHTML = '✓✓';
                ticks.style.color = '#93035c';
                break;
        }
    }

    // ============================================
    // 5. TYPING INDICATOR
    // ============================================
    const typingIndicator = document.createElement('div');
    typingIndicator.className = 'typing-indicator';
    typingIndicator.style.cssText = 'padding:4px 12px; color:#667781; font-size:13px; display:none;';
    typingIndicator.innerHTML = 'typing...';
    messagesContainer.parentNode.insertBefore(typingIndicator, messagesContainer.nextSibling);

    // Simple polling example (uncomment and point to your endpoint)
    /*
    setInterval(() => {
        if (document.hidden) return;
        fetch(window.location.pathname + '?typing=1', { headers: {'X-Requested-With': 'XMLHttpRequest'} })
            .then(r => r.json())
            .then(data => {
                typingIndicator.style.display = data.is_typing ? 'block' : 'none';
            })
            .catch(() => {});
    }, 3000);
    */

    // ============================================
    // 6. INFINITE SCROLL (Load older messages)
    // ============================================
    let isLoadingOlder = false;
    let oldestMessageId = null;

    messagesContainer.addEventListener('scroll', async () => {
        if (messagesContainer.scrollTop < 80 && !isLoadingOlder) {
            isLoadingOlder = true;

            // Get the oldest message id currently shown
            const firstBubble = messagesContainer.querySelector('.wa-bubble');
            if (firstBubble && firstBubble.dataset.messageId) {
                oldestMessageId = firstBubble.dataset.messageId;
            }

            // TODO: Backend must support ?before_id=xxx and return JSON
            // Example expected response: { messages: [ {id, content, timestamp, sender_id, html} ] }
            try {
                const res = await fetch(`${window.location.pathname}?before_id=${oldestMessageId || ''}&ajax=1`, {
                    headers: { 'X-Requested-With': 'XMLHttpRequest' }
                });

                if (res.ok) {
                    const data = await res.json();
                    if (data.messages && data.messages.length > 0) {
                        const scrollHeightBefore = messagesContainer.scrollHeight;

                        data.messages.forEach(msg => {
                            const div = document.createElement('div');
                            div.className = `wa-bubble ${msg.sender_id == CURRENT_USER_ID ? 'wa-out' : 'wa-in'}`;
                            div.innerHTML = `${msg.html}<span class="wa-time">${msg.timestamp}</span>`;
                            div.dataset.messageId = msg.id;
                            messagesContainer.insertBefore(div, messagesContainer.firstChild);
                            addLongPressListener(div);
                            addReadReceipt(div);
                        });

                        // Keep scroll position
                        messagesContainer.scrollTop = messagesContainer.scrollHeight - scrollHeightBefore;
                    }
                }
            } catch (e) {
                console.log('Infinite scroll fetch failed (backend not ready yet)');
            } finally {
                isLoadingOlder = false;
            }
        }
    });

    // ============================================
    // ENHANCED AJAX SUBMIT (supports files)
    // ============================================
    composerForm.addEventListener('submit', async function (e) {
        e.preventDefault();

        const contentField = composerForm.querySelector('[name="content"]');
        const content = contentField ? contentField.value.trim() : '';

        if (!content && !selectedFile) return;

        const formData = new FormData(composerForm);
        if (selectedFile) {
            formData.append('attachment', selectedFile);
        }

        // Optimistic bubble
        // Optimistic bubble
        const now = new Date();
        const timeStr = now.getHours().toString().padStart(2,'0') + ':' + now.getMinutes().toString().padStart(2,'0');
        const escaped = (content || '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\n/g,'<br>');

        const newBubble = document.createElement('div');
        newBubble.className = 'wa-bubble wa-out';
        newBubble.innerHTML = `${escaped || '<i>📎 Attachment</i>'}<span class="wa-time">${timeStr}</span>`;
        messagesContainer.appendChild(newBubble);

        addLongPressListener(newBubble);
        addReadReceipt(newBubble, 'delivered');   // changed from default 'sent'

        scrollToBottom(true);


        if (contentField) contentField.value = '';
        if (selectedFile) {
            const preview = composer.querySelector('.file-preview');
            if (preview) preview.remove();
            selectedFile = null;
        }

        const sendBtn = composerForm.querySelector('.wa-send');
        if (sendBtn) sendBtn.disabled = true;

        try {
            const response = await fetch(composerForm.action || window.location.pathname, {
                method: 'POST',
                body: formData,
                headers: { 'X-Requested-With': 'XMLHttpRequest' },
                credentials: 'same-origin'
            });

            if (response.ok) {
                window.location.reload(); // simple & reliable
            } else {
                newBubble.style.opacity = '0.5';
            }
        } catch (err) {
            newBubble.style.opacity = '0.5';
        } finally {
            if (sendBtn) sendBtn.disabled = false;
        }
    });

    // Keyboard support
    const contentInput = composerForm.querySelector('[name="content"]');
    if (contentInput) {
        contentInput.addEventListener('keydown', function (e) {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                composerForm.dispatchEvent(new Event('submit', { cancelable: true }));
            }
        });

        if (contentInput.tagName === 'TEXTAREA') {
            contentInput.addEventListener('input', function () {
                this.style.height = 'auto';
                this.style.height = Math.min(this.scrollHeight, 120) + 'px';
            });
        }
        setTimeout(() => contentInput.focus(), 400);
    }

    console.log('%c[gs_messages] All chat enhancements loaded successfully ✅', 'color:#25D366');
});