document.addEventListener('DOMContentLoaded', () => {
    const chatContainer = document.getElementById('chat-messages-container');
    const answerInput = document.getElementById('user-answer-input');
    const sendBtn = document.getElementById('send-answer-btn');
    const micBtn = document.getElementById('voice-input-btn');
    const endBtn = document.getElementById('end-interview-btn');
    const progressBar = document.getElementById('interview-progress-bar');
    const progressText = document.getElementById('question-progress-text');
    const typingIndicator = document.getElementById('typing-indicator');
    const recordingStatus = document.getElementById('recording-status');

    let isRecording = false;
    let recognition = null;
    let currentQuestionNumber = 0;

    // Scroll to bottom helper
    function scrollToBottom() {
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }

    // Append Chat Bubble
    function appendBubble(text, sender) {
        const bubble = document.createElement('div');
        bubble.className = `chat-bubble chat-bubble-${sender === 'user' ? 'user' : 'ai'}`;
        
        if (sender === 'ai') {
            bubble.innerHTML = `<strong>AI Interviewer:</strong> ${text}`;
        } else {
            bubble.innerHTML = `<strong>You:</strong> ${text}`;
        }
        
        // Insert before typing indicator
        chatContainer.insertBefore(bubble, typingIndicator);
        scrollToBottom();
    }

    // Toggle typing loader
    function showLoader(show) {
        if (show) {
            typingIndicator.classList.remove('d-none');
        } else {
            typingIndicator.classList.add('d-none');
        }
        scrollToBottom();
    }

    // Set controls disabled
    function setInputsDisabled(disabled) {
        answerInput.disabled = disabled;
        sendBtn.disabled = disabled;
        if (disabled) {
            answerInput.value = '';
        } else {
            answerInput.focus();
        }
    }

    // Fetch Next Question
    async function loadNextQuestion() {
        showLoader(true);
        try {
            const response = await fetch(`/interview/session/${interviewId}/next_question`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' }
            });
            const data = await response.json();
            showLoader(false);

            if (data.status === 'completed') {
                window.location.href = data.redirect_url;
                return;
            }

            if (data.status === 'continue') {
                currentQuestionNumber = data.question_number;
                appendBubble(data.question, 'ai');
                
                // Update progress metrics
                const rawPercent = Math.min(((currentQuestionNumber - 1) / maxQuestions) * 100, 100);
                progressBar.style.width = `${rawPercent}%`;
                progressBar.setAttribute('aria-valuenow', rawPercent);
                progressText.textContent = `Question ${currentQuestionNumber} of ${maxQuestions}`;
                
                setInputsDisabled(false);
            }
        } catch (err) {
            showLoader(false);
            appendBubble("Network error retrieving question. Please check connections.", 'ai');
        }
    }

    // Submit Answer
    async function submitUserAnswer() {
        const text = answerInput.value.trim();
        if (!text) return;

        appendBubble(text, 'user');
        setInputsDisabled(true);
        showLoader(true);

        try {
            const response = await fetch(`/interview/session/${interviewId}/submit_answer`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ answer: text })
            });
            const data = await response.json();
            
            if (data.status === 'completed') {
                showLoader(false);
                window.location.href = data.redirect_url;
            } else {
                // If continue, load the next question
                loadNextQuestion();
            }
        } catch (err) {
            showLoader(false);
            appendBubble("System evaluation failure. Please resubmit your response.", 'ai');
            setInputsDisabled(false);
            answerInput.value = text; // restore answer
        }
    }

    // End Interview Session Early
    async function finishSession() {
        if (!confirm("Are you sure you want to end this interview now and review the final report?")) return;

        setInputsDisabled(true);
        showLoader(true);

        try {
            const response = await fetch(`/interview/session/${interviewId}/finish`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' }
            });
            const data = await response.json();
            showLoader(false);
            window.location.href = data.redirect_url;
        } catch (err) {
            showLoader(false);
            alert("Error ending interview. Please try again.");
            setInputsDisabled(false);
        }
    }

    // Initialize Web Speech API Speech Recognition
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SpeechRecognition) {
        recognition = new SpeechRecognition();
        recognition.continuous = true;
        recognition.interimResults = false;
        recognition.lang = 'en-US';

        recognition.onstart = () => {
            isRecording = true;
            micBtn.classList.remove('btn-glass-outline');
            micBtn.classList.add('btn-danger', 'text-white');
            recordingStatus.classList.remove('d-none');
        };

        recognition.onend = () => {
            isRecording = false;
            micBtn.classList.remove('btn-danger', 'text-white');
            micBtn.classList.add('btn-glass-outline');
            recordingStatus.classList.add('d-none');
        };

        recognition.onresult = (event) => {
            const lastResultIndex = event.results.length - 1;
            const transcript = event.results[lastResultIndex][0].transcript;
            
            // Append transcribed words to answer text area
            if (answerInput.value.trim() === '') {
                answerInput.value = transcript.trim();
            } else {
                answerInput.value = answerInput.value.trim() + " " + transcript.trim();
            }
        };

        recognition.onerror = (e) => {
            console.error("Speech Recognition Error", e);
            recognition.stop();
        };

        micBtn.addEventListener('click', () => {
            if (isRecording) {
                recognition.stop();
            } else {
                recognition.start();
            }
        });
    } else {
        // Speech API is not supported in current browser
        micBtn.style.display = 'none';
    }

    // Trigger events
    sendBtn.addEventListener('click', submitUserAnswer);
    answerInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            submitUserAnswer();
        }
    });

    endBtn.addEventListener('click', finishSession);

    // Bootstrap first question
    setTimeout(loadNextQuestion, 1500);
});
