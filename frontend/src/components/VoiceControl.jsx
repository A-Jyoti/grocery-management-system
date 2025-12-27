import React, { useState, useRef } from 'react';
import { Mic, Square, Loader2, Volume2 } from 'lucide-react';
import api from '../api';

const VoiceControl = ({ onResponse }) => {
    const [recording, setRecording] = useState(false);
    const [processing, setProcessing] = useState(false);
    const [responseText, setResponseText] = useState("");

    const mediaRecorderRef = useRef(null);
    const audioChunksRef = useRef([]);

    const [isListening, setIsListening] = useState(false);
    const audioContextRef = useRef(null);
    const analyserRef = useRef(null);
    const silenceStartRef = useRef(null);
    const rafIdRef = useRef(null);

    // Config
    const SILENCE_THRESHOLD = 15; // Volume threshold (0-255)
    const SILENCE_DURATION = 1500; // ms to wait before sending

    const startRecording = async () => {
        setResponseText("Listening...");
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });

            // Setup Audio Analysis for VAD
            audioContextRef.current = new (window.AudioContext || window.webkitAudioContext)();
            const source = audioContextRef.current.createMediaStreamSource(stream);
            const analyser = audioContextRef.current.createAnalyser();
            analyser.fftSize = 256;
            source.connect(analyser);
            analyserRef.current = analyser;

            mediaRecorderRef.current = new MediaRecorder(stream);
            audioChunksRef.current = [];

            mediaRecorderRef.current.ondataavailable = (event) => {
                if (event.data.size > 0) {
                    audioChunksRef.current.push(event.data);
                }
            };

            mediaRecorderRef.current.onstop = sendAudio;
            mediaRecorderRef.current.start();

            setRecording(true);
            setIsListening(true);
            detectSilence();
            console.log("[VoiceControl] Recording started.");

        } catch (error) {
            console.error("[VoiceControl] Error accessing microphone:", error);
            alert("Could not access microphone.");
        }
    };

    const detectSilence = () => {
        if (!analyserRef.current || !isListening) return;

        const dataArray = new Uint8Array(analyserRef.current.frequencyBinCount);
        analyserRef.current.getByteFrequencyData(dataArray);

        // Average volume
        const volume = dataArray.reduce((acc, val) => acc + val, 0) / dataArray.length;

        // Debug Volume (Optional)
        // if (volume > 2) console.log("Volume:", volume);

        if (volume < SILENCE_THRESHOLD) {
            if (!silenceStartRef.current) {
                silenceStartRef.current = Date.now();
                // console.log("Silence detected...");
            } else if (Date.now() - silenceStartRef.current > SILENCE_DURATION) {
                console.log("[VoiceControl] Silence threshold met. Stopping recording.");
                stopRecording();
                return;
            }
        } else {
            silenceStartRef.current = null; // Reset silence timer if noise detected
        }

        rafIdRef.current = requestAnimationFrame(detectSilence);
    };

    const stopRecording = () => {
        if (rafIdRef.current) cancelAnimationFrame(rafIdRef.current);
        silenceStartRef.current = null;

        if (mediaRecorderRef.current && mediaRecorderRef.current.state === 'recording') {
            mediaRecorderRef.current.stop();
            // Stop tracks
            mediaRecorderRef.current.stream.getTracks().forEach(track => track.stop());
            if (audioContextRef.current) audioContextRef.current.close();
            console.log("[VoiceControl] Recorder stopped.");
        }

        setRecording(false);
        setIsListening(false);
        setProcessing(true);
        setResponseText("Processing...");
    };

    const sendAudio = async () => {
        console.log("[VoiceControl] Sending audio...", audioChunksRef.current.length);
        if (audioChunksRef.current.length === 0) {
            console.warn("[VoiceControl] No audio chunks recorded.");
            setProcessing(false);
            setResponseText("No voice detected.");
            return;
        }

        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
        const formData = new FormData();
        formData.append('file', audioBlob, 'command.wav');

        console.log("[VoiceControl] Audio Size:", audioBlob.size);

        try {
            const response = await api.post('/voice-command', formData, {
                responseType: 'blob', // Expecting audio bytes
            });

            console.log("[VoiceControl] Received response from backend", response.status);

            // Extract text from header if available
            const textHeader = response.headers['x-response-text'];
            if (textHeader) {
                setResponseText(textHeader);
            }

            // Extract history from header
            const historyHeader = response.headers['x-chat-history'];
            if (historyHeader && onResponse) {
                try {
                    const history = JSON.parse(historyHeader);
                    console.log("[VoiceControl] History parsed:", history.length);
                    onResponse(history);
                } catch (e) {
                    console.error("[VoiceControl] Failed to parse history header", e);
                }
            }

            // Play the returned audio
            if (response.data && response.data.size > 0) {
                const audioUrl = URL.createObjectURL(response.data);
                const audio = new Audio(audioUrl);

                audio.onended = () => {
                    // Auto-restart listening if in conversational mode
                    // For safety, we can add a small delay or check a flag
                    // We'll just restart immediately for fluid convo
                    if (!processing) { // check if not already processing something else
                        console.log("[VoiceControl] Auto-restarting...");
                        setTimeout(() => startRecording(), 500);
                    }
                };

                audio.play();
            } else {
                console.warn("[VoiceControl] Empty audio response.");
                setResponseText("No audio response.");
            }

        } catch (error) {
            console.error("[VoiceControl] Error sending voice command:", error);
            setResponseText("Error: " + (error.response?.status || error.message));
        } finally {
            setProcessing(false);
        }
    };

    return (
        <div className="fixed bottom-8 right-8 flex items-center space-x-4">
            {responseText && (
                <div className="bg-white px-4 py-2 rounded-lg shadow-lg border border-slate-200 animate-fade-in-up max-w-xs">
                    <p className="text-sm text-slate-700">{responseText}</p>
                </div>
            )}

            <button
                onClick={recording ? stopRecording : startRecording}
                disabled={processing}
                className={`
                    h-16 w-16 rounded-full shadow-xl flex items-center justify-center transition-all duration-300 transform hover:scale-110 focus:outline-none ring-4
                    ${recording ? 'bg-red-500 ring-red-200 animate-pulse' : 'bg-indigo-600 ring-indigo-200 hover:bg-indigo-700'}
                    ${processing ? 'bg-slate-400 cursor-not-allowed ring-slate-200' : ''}
                `}
            >
                {processing ? (
                    <Loader2 className="h-8 w-8 text-white animate-spin" />
                ) : recording ? (
                    <Square className="h-6 w-6 text-white bg-transparent fill-current" />
                ) : (
                    <Mic className="h-8 w-8 text-white" />
                )}
            </button>
        </div>
    );
};

export default VoiceControl;
