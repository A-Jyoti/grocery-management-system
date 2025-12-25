import React, { useState, useRef } from 'react';
import { Mic, Square, Loader2, Volume2 } from 'lucide-react';
import api from '../api';

const VoiceControl = () => {
    const [recording, setRecording] = useState(false);
    const [processing, setProcessing] = useState(false);
    const [responseText, setResponseText] = useState("");

    const mediaRecorderRef = useRef(null);
    const audioChunksRef = useRef([]);

    const startRecording = async () => {
        setResponseText("");
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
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
        } catch (error) {
            console.error("Error accessing microphone:", error);
            alert("Could not access microphone.");
        }
    };

    const stopRecording = () => {
        if (mediaRecorderRef.current && recording) {
            mediaRecorderRef.current.stop();
            setRecording(false);
            setProcessing(true);
        }
    };

    const sendAudio = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
        const formData = new FormData();
        formData.append('file', audioBlob, 'command.wav');

        try {
            const response = await api.post('/voice-command', formData, {
                responseType: 'blob', // Expecting audio bytes
            });

            // Extract text from header if available
            const textHeader = response.headers['x-response-text'];
            if (textHeader) {
                setResponseText(textHeader);
            }

            // Play the returned audio
            const audioUrl = URL.createObjectURL(response.data);
            const audio = new Audio(audioUrl);
            audio.play();

        } catch (error) {
            console.error("Error sending voice command:", error);
            setResponseText("Error processing command.");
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
