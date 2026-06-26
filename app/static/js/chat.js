document.addEventListener('DOMContentLoaded', () => {
    const scroller = document.getElementById('chat-scroller');
    const input = document.getElementById('chat-input-field');
    const sendBtn = document.getElementById('chat-send-btn');
    const loader = document.getElementById('chat-typing-loader');
    const shortcuts = document.querySelectorAll('.chat-shortcut-btn');

    let chatHistory = []; // Tracks lookback logs: [{message: '...', is_user: true/false}]

    function scrollToBottom() {
        scroller.scrollTop = scroller.scrollHeight;
    }

    // Markdown Parser Helper
    function parseMarkdown(text) {
        // Escaped HTML tags to prevent XSS
        let clean = text
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;");

        // Code blocks: ```python ... ```
        clean = clean.replace(/```(\w*)\n([\s\S]*?)```/g, (match, lang, code) => {
            return `<pre class="p-3 my-2 rounded text-indigo small" style="background: #090d16; border: 1px solid var(--glass-border); font-family: monospace; overflow-x: auto;"><code>${code.trim()}</code></pre>`;
        });

        // Inline code: `code`
        clean = clean.replace(/`([^`]+)`/g, '<code class="bg-dark px-1 py-0.5 rounded text-indigo small">$1</code>');

        // Bold text: **text**
        clean = clean.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');

        // Lists: * item or - item
        clean = clean.replace(/^(?:\*|-)\s+(.+)$/gm, '<li>$1</li>');
        clean = clean.replace(/(<li>.*<\/li>)/gs, '<ul class="mb-2">$1</ul>');

        // Double new lines into spacing
        clean = clean.replace(/\n\n/g, '<br><br>');
        clean = clean.replace(/\n/g, '<br>');

        return clean;
    }

    function appendBubble(text, sender) {
        const bubble = document.createElement('div');
        bubble.className = `chat-bubble chat-bubble-${sender === 'user' ? 'user' : 'ai'}`;
        
        const formatted = parseMarkdown(text);
        if (sender === 'ai') {
            bubble.innerHTML = `<strong>AI Assistant:</strong><div class="mt-1 small">${formatted}</div>`;
        } else {
            bubble.innerHTML = `<strong>You:</strong><div class="mt-1 small">${formatted}</div>`;
        }
        
        scroller.insertBefore(bubble, loader);
        scrollToBottom();
    }

    function showLoader(show) {
        if (show) {
            loader.classList.remove('d-none');
        } else {
            loader.classList.add('d-none');
        }
        scrollToBottom();
    }

    async function sendMessage(msgText) {
        const text = msgText || input.value.trim();
        if (!text) return;

        appendBubble(text, 'user');
        chatHistory.push({ message: text, is_user: true });
        
        input.value = '';
        input.disabled = true;
        sendBtn.disabled = true;
        showLoader(true);

        try {
            const response = await fetch('/chat/message', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message: text, history: chatHistory })
            });
            const data = await response.json();
            
            showLoader(false);
            input.disabled = false;
            sendBtn.disabled = false;
            input.focus();

            if (data.reply) {
                appendBubble(data.reply, 'ai');
                chatHistory.push({ message: data.reply, is_user: false });
            } else {
                appendBubble(`Error processing message: ${data.error || 'Server error'}`, 'ai');
            }
        } catch (err) {
            showLoader(false);
            input.disabled = false;
            sendBtn.disabled = false;
            appendBubble("Network connection error. Please try again.", 'ai');
        }
    }

    sendBtn.addEventListener('click', () => sendMessage());
    input.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    // Shortcuts click actions
    shortcuts.forEach(btn => {
        btn.addEventListener('click', () => {
            const prompt = btn.textContent;
            sendMessage(prompt);
        });
    });
});
