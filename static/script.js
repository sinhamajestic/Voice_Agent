document.addEventListener("DOMContentLoaded", () => {
    // --- Elements ---
    const micButton = document.getElementById('mic-button');
    const statusText = document.getElementById('status-text');
    const audioPlayer = document.getElementById('agent-audio-player');

    // --- State ---
    const sessionId = crypto.randomUUID();
    let appState = 'ready'; // ready | recording | thinking | speaking
    let mediaRecorder;
    let audioChunks = [];

    // --- UI Controller ---
    function setAppState(newState) {
        appState = newState;
        const isTransient = ['thinking', 'speaking'].includes(appState);
        micButton.disabled = isTransient;

        document.querySelectorAll('.mic-icon').forEach(icon => icon.classList.add('hidden'));
        const activeIcon = document.querySelector(`.mic-icon[data-state="${appState}"]`);
        if (activeIcon) activeIcon.classList.remove('hidden');

        micButton.classList.toggle('is-recording', appState === 'recording');
        micButton.classList.toggle('is-speaking', appState === 'speaking');

        const statusMessages = {
            ready: 'Tap to Speak',
            recording: 'Listening...',
            thinking: 'Thinking...',
            speaking: 'Speaking...',
        };
        statusText.textContent = statusMessages[appState] || '';
    }

    // --- Event Handlers ---
    micButton.addEventListener('click', () => {
        if (appState === 'ready') startRecording();
        else if (appState === 'recording') stopRecording();
    });

    // --- Core Logic ---
    async function playAgentResponse(audioUrl) {
        setAppState('speaking');
        try {
            audioPlayer.src = audioUrl; // Accepts both http(s) URLs and data: URLs
            await audioPlayer.play();
            audioPlayer.onended = () => setAppState('ready');
        } catch (err) {
            console.error("Audio play failed:", err);
            statusText.textContent = "Error playing audio.";
            setAppState('ready');
        }
    }

    async function submitAudio(audioBlob) {
        setAppState('thinking');
        const formData = new FormData();
        formData.append("file", audioBlob, "recording.webm");

        try {
            const res = await fetch(`/agent/chat_audio/${sessionId}`, {
                method: "POST",
                body: formData,
            });
            const data = await res.json();

            // The server may return 200 with an error audio for soft failures
            // (e.g. transcription couldn't make out the speech). In that case
            // we still play the audio so the user hears guidance.
            if (data && data.audio_url) {
                await playAgentResponse(data.audio_url);
            } else {
                throw new Error(data.detail || "Server error");
            }
        } catch (error) {
            console.error(error);
            statusText.textContent = `Error: ${error.message}`;
            setAppState('ready');
        }
    }

    // --- MediaRecorder ---
    async function startRecording() {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            audioChunks = [];
            mediaRecorder = new MediaRecorder(stream);
            mediaRecorder.ondataavailable = e => audioChunks.push(e.data);
            mediaRecorder.onstop = () => {
                stream.getTracks().forEach(track => track.stop());
                const audioBlob = new Blob(audioChunks, { type: "audio/webm" });
                if (audioBlob.size > 1000) {
                    submitAudio(audioBlob);
                } else {
                    setAppState('ready');
                }
            };
            mediaRecorder.start();
            setAppState('recording');
        } catch (error) {
            console.error(error);
            statusText.textContent = "Mic permission denied.";
        }
    }

    function stopRecording() {
        if (mediaRecorder && mediaRecorder.state === "recording") mediaRecorder.stop();
    }

    setAppState('ready');
});
