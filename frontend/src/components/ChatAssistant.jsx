import React, { useEffect, useRef } from 'react';
import { MessageCircle, User, Bot, X } from 'lucide-react';

const ChatAssistant = ({ history, isOpen, onClose }) => {
    const scrollRef = useRef(null);

    useEffect(() => {
        if (scrollRef.current) {
            scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
        }
    }, [history, isOpen]);

    if (!isOpen) return null;

    return (
        <div className="fixed bottom-28 right-8 w-80 bg-white rounded-2xl shadow-xl border border-slate-200 overflow-hidden flex flex-col max-h-96 z-50 animate-fade-in-up">
            <div className="bg-slate-900 px-4 py-3 flex items-center justify-between">
                <div className="flex items-center">
                    <MessageCircle className="h-5 w-5 text-green-400 mr-2" />
                    <h3 className="text-white font-bold text-sm">Grocery Assistant</h3>
                </div>
                <button onClick={onClose} className="text-slate-400 hover:text-white transition">
                    <X className="h-5 w-5" />
                </button>
            </div>

            <div ref={scrollRef} className="flex-1 overflow-y-auto p-4 space-y-4 bg-slate-50">
                {history.length === 0 ? (
                    <div className="text-center text-slate-400 text-sm mt-10">
                        <p>No messages yet.</p>
                        <p className="text-xs mt-2">Tap the mic to start talking!</p>
                    </div>
                ) : (
                    history.map((msg, index) => (
                        <div
                            key={index}
                            className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
                        >
                            <div
                                className={`
                                    max-w-[85%] rounded-2xl px-3 py-2 text-sm shadow-sm
                                    ${msg.role === 'user'
                                        ? 'bg-indigo-600 text-white rounded-br-none'
                                        : 'bg-white text-slate-800 border border-slate-200 rounded-bl-none'}
                                `}
                            >
                                <p>{msg.content}</p>
                            </div>
                        </div>
                    ))
                )}
            </div>
        </div>
    );
};

export default ChatAssistant;
