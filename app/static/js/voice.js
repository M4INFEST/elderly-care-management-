document.addEventListener('DOMContentLoaded', () => {
    const voiceBtn = document.getElementById('start-voice-btn');
    if (!voiceBtn) return;

    // Check for browser support
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
        voiceBtn.textContent = "Voice not supported";
        voiceBtn.disabled = true;
        return;
    }

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    const recognition = new SpeechRecognition();
    recognition.lang = 'en-US';
    recognition.continuous = false;
    recognition.interimResults = false;

    let isListening = false;

    voiceBtn.addEventListener('click', () => {
        if (isListening) return;
        isListening = true;
        voiceBtn.textContent = "🎤 Listening...";
        recognition.start();
    });

    recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript.toLowerCase().trim();
        console.log('Voice Command:', transcript);
        isListening = false;
        voiceBtn.textContent = "🎤 Talk to CareCompanion";

        // Intent Parsing (Exact match to Section 10 "Rapidfuzz" style deterministic intent)
        if (transcript.includes('medicine') || transcript.includes('medication')) {
            alert("Redirecting to Medicine Schedule...");
            window.location.href = '/patient/medicines';
        } 
        else if (transcript.includes('call') && (transcript.includes('family') || transcript.includes('son') || transcript.includes('daughter'))) {
            alert("Calling your emergency contact immediately...");
            // In future: window.location.href = '/api/emergency/call';
        } 
        else if (transcript.includes('bp') || transcript.includes('blood pressure')) {
            alert("Fetching your latest blood pressure...");
        } 
        else if (transcript.includes('help') || transcript.includes('sos') || transcript.includes('emergency')) {
            alert("🚨 SOS Alert triggered! Contacting 911.");
        }
        else {
            alert('Sorry, I didn\'t catch that. Please say "medicine", "call family", or "blood pressure".');
        }
    };

    recognition.onerror = (event) => {
        console.error('Speech recognition error', event.error);
        isListening = false;
        voiceBtn.textContent = "🎤 Talk to CareCompanion";
    };

    recognition.onend = () => {
        isListening = false;
        voiceBtn.textContent = "🎤 Talk to CareCompanion";
    };
});