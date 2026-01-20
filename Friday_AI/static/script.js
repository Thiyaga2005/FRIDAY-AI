document.addEventListener('DOMContentLoaded', () => {
    const chatHistory = document.getElementById('chat-history');
    const userInput = document.getElementById('user-input');
    const sendBtn = document.getElementById('send-btn');
    const micBtn = document.getElementById('mic-btn');
    const clockElement = document.getElementById('clock');
    const batteryElement = document.getElementById('battery-level');

    // --- Clock Functionality ---
    function updateTime() {
        const now = new Date();
        clockElement.textContent = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    }
    setInterval(updateTime, 1000);
    updateTime();

    // --- Battery Status (Mockup/Real if supported) ---
    async function updateBattery() {
        if ('getBattery' in navigator) {
            try {
                const battery = await navigator.getBattery();
                const update = () => {
                    batteryElement.textContent = `${Math.round(battery.level * 100)}%`;
                };
                update();
                battery.addEventListener('levelchange', update);
            } catch (e) {
                console.log('Battery API not supported');
            }
        }
    }
    updateBattery();

    // --- Speech Recognition ---
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    let recognition;
    let isListening = false;
    let shouldListen = false; // Flag to control auto-restart

    if (SpeechRecognition) {
        recognition = new SpeechRecognition();
        recognition.continuous = true; // Changed to true for continuous listening
        recognition.lang = 'en-US';
        recognition.interimResults = false;

        recognition.onstart = () => {
            isListening = true;
            micBtn.classList.add('listening');
            document.querySelector('.status-text').textContent = "Listening...";
        };

        recognition.onend = () => {
            isListening = false;
            micBtn.classList.remove('listening');
            document.querySelector('.status-text').textContent = "Processing...";

            // Auto-restart if we haven't commanded it to stop
            if (shouldListen) {
                try {
                    recognition.start();
                } catch (error) {
                    console.log("Recognition restart blocked/failed", error);
                }
            }
        };

        recognition.onresult = (event) => {
            // Loop through results because continuous mode might return multiple
            for (let i = event.resultIndex; i < event.results.length; ++i) {
                if (event.results[i].isFinal) {
                    const transcript = event.results[i][0].transcript;
                    userInput.value = transcript;
                    handleCommand(transcript);
                }
            }
        };

        recognition.onerror = (event) => {
            console.error("Speech Recognition Error", event.error);
            if (event.error === 'not-allowed') {
                shouldListen = false; // Stop if permission denied
            }
        };
    } else {
        micBtn.style.display = 'none';
        addMessage("System", "Voice recognition not supported in this browser. Please use Chrome/Edge.", "ai-message");
    }

    // Toggle listening
    micBtn.addEventListener('click', () => {
        if (!recognition) return;

        if (isListening) {
            shouldListen = false;
            recognition.stop();
        } else {
            shouldListen = true;
            recognition.start();
        }
    });

    // --- Messaging Interface ---
    function addMessage(sender, text, className) {
        const msgDiv = document.createElement('div');
        msgDiv.className = `message ${className}`;

        const contentDiv = document.createElement('div');
        contentDiv.className = 'content';
        contentDiv.textContent = text;

        const timeDiv = document.createElement('div');
        timeDiv.className = 'timestamp';
        timeDiv.textContent = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

        msgDiv.appendChild(contentDiv);
        msgDiv.appendChild(timeDiv);

        chatHistory.appendChild(msgDiv);
        chatHistory.scrollTop = chatHistory.scrollHeight;
    }

    async function handleCommand(command) {
        if (!command.trim()) return;

        const lowerCommand = command.toLowerCase();

        // Check for exit commands to stop continuous listening
        if (lowerCommand.includes('stop') || lowerCommand.includes('exit') || lowerCommand.includes('goodbye')) {
            shouldListen = false;
            if (recognition && isListening) recognition.stop();
            addMessage('You', command, 'user-message');
            addMessage('Friday', "Stopping voice recognition. Goodbye, Sir.", 'ai-message');
            speak("Stopping voice recognition. Goodbye, Sir.");
            return;
        }

        // User Message
        addMessage('You', command, 'user-message');
        userInput.value = '';

        try {
            const response = await fetch('/process_command', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ query: command })
            });

            const data = await response.json();

            // AI Response
            if (data.response) {
                addMessage('Friday', data.response, 'ai-message');
                speak(data.response);
            }

            // Handle Actions
            if (data.action) {
                handleAction(data.action);
            }

        } catch (error) {
            console.error('Error:', error);
            addMessage('System', 'Error connecting to Friday core systems.', 'ai-message');
        }
    }

    function handleAction(action) {
        if (action.type === 'open_url') {
            window.open(action.url, '_blank');
        } else if (action.type === 'play_music') {
            // If the server plays music, we might just notify. 
            // Ideally, we could stream it here, but current app.py plays locally on server.
            console.log("Music triggered on server");
        }
    }

    // --- Speech Synthesis (Client Side) ---
    function speak(text) {
        const synth = window.speechSynthesis;
        const utterance = new SpeechSynthesisUtterance(text);

        // Try to find a good voice
        let voices = synth.getVoices();
        // Just picking the first one for now, or a female one if available
        // Note: Voices load asynchronously in some browsers.

        synth.speak(utterance);
    }

    // Event Listeners
    sendBtn.addEventListener('click', () => {
        handleCommand(userInput.value);
    });

    userInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            handleCommand(userInput.value);
        }
    });
});
