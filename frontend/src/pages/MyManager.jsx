import React, { useState, useRef, useEffect } from 'react';
import { Send, Mic, Image as ImageIcon, Bot, Sparkles } from 'lucide-react';
import { motion } from 'framer-motion';

const MyManager = ({ chatHistory = [] }) => {
    const [messages, setMessages] = useState([
        { role: 'assistant', content: 'Hello! I am your kitchen manager. Ask me to check inventory, suggest recipes, or restock items.' },
        ...chatHistory
    ]);
    const [input, setInput] = useState('');
    const scrollRef = useRef(null);

    // Sync with props if they change
    useEffect(() => {
        if (chatHistory.length > 0) {
            setMessages(prev => {
                const newMessages = chatHistory.filter(newMsg =>
                    !prev.some(existingMsg => existingMsg.content === newMsg.content && existingMsg.role === newMsg.role)
                );
                return [...prev, ...newMessages];
            });
        }
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [chatHistory]);

    useEffect(() => {
        if (scrollRef.current) {
            scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
        }
    }, [messages]);

    const handleSend = async () => {
        if (!input.trim()) return;

        const userText = input;
        const newMsg = { role: 'user', content: userText };
        setMessages(prev => [...prev, newMsg]);
        setInput('');

        try {
            const response = await fetch('http://localhost:8000/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message: userText })
            });

            if (!response.ok) throw new Error("Network error");

            const data = await response.json();

            setMessages(prev => [...prev, {
                role: 'assistant',
                content: data.response
            }]);

        } catch (error) {
            console.error("Chat Error:", error);
            setMessages(prev => [...prev, {
                role: 'assistant',
                content: "I'm having trouble connecting to my brain right now. Please try again."
            }]);
        }
    };

    return (
        <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="h-[calc(100vh-8rem)] flex flex-col lg:flex-row gap-6 pb-20 pt-6"
        >
            {/* Chat Area */}
            <div className="flex-1 flex flex-col glass-card overflow-hidden h-full relative z-10">
                <div className="p-4 border-b border-slate-100 bg-white/50 backdrop-blur-sm flex justify-between items-center">
                    <div className="flex items-center gap-3">
                        <div className="bg-indigo-100 p-2 rounded-full">
                            <Bot className="w-6 h-6 text-indigo-600" />
                        </div>
                        <div>
                            <h2 className="font-bold text-slate-800">Kitchen Manager</h2>
                            <p className="text-xs text-green-600 flex items-center gap-1">
                                <span className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></span>
                                Online
                            </p>
                        </div>
                    </div>
                </div>

                <div className="flex-1 overflow-y-auto p-4 space-y-6" ref={scrollRef}>
                    {messages.map((msg, idx) => (
                        <div key={idx} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                            <div className={`
                                max-w-[80%] rounded-2xl px-5 py-3 shadow-sm text-sm leading-relaxed
                                ${msg.role === 'user'
                                    ? 'bg-gradient-to-r from-indigo-600 to-indigo-500 text-white rounded-br-sm'
                                    : 'bg-white text-slate-700 border border-slate-100 rounded-bl-sm'}
                            `}>
                                {msg.content}
                            </div>
                        </div>
                    ))}
                </div>

                <div className="p-4 bg-white/60 border-t border-slate-100">
                    <div className="flex items-center gap-2 bg-white border border-slate-200 rounded-full px-4 py-2 shadow-sm focus-within:ring-2 focus-within:ring-indigo-500/20 transition-all">
                        <input
                            type="text"
                            value={input}
                            onChange={(e) => setInput(e.target.value)}
                            onKeyDown={(e) => e.key === 'Enter' && handleSend()}
                            placeholder="Ask me for a recipe..."
                            className="flex-1 bg-transparent outline-none text-slate-700 placeholder:text-slate-400"
                        />
                        <button className="text-slate-400 hover:text-indigo-600 transition-colors">
                            <Mic className="w-5 h-5" />
                        </button>
                        <button
                            onClick={handleSend}
                            className="bg-indigo-600 hover:bg-indigo-700 text-white p-2 rounded-full transition-transform hover:scale-105"
                        >
                            <Send className="w-4 h-4" />
                        </button>
                    </div>
                </div>
            </div>

            {/* Visualizer Area (Placeholder) */}
            <div className="hidden lg:flex w-1/3 flex-col gap-4">
                <div className="glass-card flex-1 flex flex-col items-center justify-center p-8 text-center border-dashed border-2 border-indigo-200 bg-indigo-50/30">
                    <div className="bg-indigo-100 p-4 rounded-full mb-4 animate-bounce-slow">
                        <Sparkles className="w-12 h-12 text-indigo-500" />
                    </div>
                    <h3 className="text-xl font-bold text-indigo-900 mb-2">Recipe Visualizer</h3>
                    <p className="text-indigo-600/80 mb-6 max-w-xs">
                        Ask Gemini to cook something, and see the magic happen here!
                    </p>
                    <div className="w-full h-48 bg-white/60 rounded-xl flex items-center justify-center border border-indigo-100">
                        <span className="text-indigo-300 text-sm italic flex items-center gap-2">
                            <ImageIcon className="w-4 h-4" />
                            Waiting for recipe...
                        </span>
                    </div>
                </div>
            </div>
        </motion.div>
    );
};

export default MyManager;
