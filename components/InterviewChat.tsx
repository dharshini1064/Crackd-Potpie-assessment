'use client';

import { useState, useRef, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { Send, Loader2 } from 'lucide-react';
import { useInterviewStream } from '@/hooks/useInterviewStream';

interface Message {
    role: 'ai' | 'user';
    content: string;
    timestamp: Date;
    feedback?: string;
}

export function InterviewChat({ sessionId }: { sessionId: string }) {
    const router = useRouter();
    const [messages, setMessages] = useState<Message[]>([]);
    const [inputValue, setInputValue] = useState('');
    const messagesEndRef = useRef<HTMLDivElement>(null);

    const { currentMessage, isStreaming, error, sendResponse, isComplete } = useInterviewStream(sessionId);

    // Fetch first question on mount
    useEffect(() => {
        const fetchFirstQuestion = async () => {
            try {
                // Check if we have a session with first_question in localStorage
                const sessionKey = `interview_${sessionId}`;
                const savedSession = localStorage.getItem(sessionKey);

                if (savedSession) {
                    const session = JSON.parse(savedSession);
                    if (session.first_question && messages.length === 0) {
                        setMessages([{
                            role: 'ai',
                            content: session.first_question,
                            timestamp: new Date()
                        }]);
                    }
                }
            } catch (error) {
                console.error('Failed to load first question:', error);
            }
        };

        fetchFirstQuestion();
    }, [sessionId]);

    // Auto-scroll to bottom
    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [messages, currentMessage]);

    // Add AI message when streaming completes
    useEffect(() => {
        if (!isStreaming && currentMessage && messages[messages.length - 1]?.role !== 'ai') {
            setMessages(prev => [...prev, {
                role: 'ai',
                content: currentMessage,
                timestamp: new Date()
            }]);
        }
    }, [isStreaming, currentMessage]);

    // Handle interview completion
    useEffect(() => {
        if (isComplete) {
            setTimeout(() => {
                router.push(`/report/${sessionId}`);
            }, 2000);
        }
    }, [isComplete, sessionId, router]);

    const handleSend = async () => {
        if (!inputValue.trim() || isStreaming) return;

        // Add user message
        const userMessage: Message = {
            role: 'user',
            content: inputValue,
            timestamp: new Date()
        };
        setMessages(prev => [...prev, userMessage]);
        setInputValue('');

        // Send to AI
        await sendResponse(inputValue);
    };

    const handleKeyDown = (e: React.KeyboardEvent) => {
        if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) {
            e.preventDefault();
            handleSend();
        }
    };

    return (
        <div className="flex flex-col h-full">
            {/* Messages Area */}
            <div className="flex-1 overflow-y-auto p-6 space-y-6">
                {messages.length === 0 && !currentMessage && (
                    <div className="text-center py-12">
                        <div className="w-16 h-16 bg-gradient-to-br from-blue-100 to-indigo-100 rounded-2xl flex items-center justify-center mx-auto mb-4">
                            <Send className="w-8 h-8 text-blue-600" />
                        </div>
                        <h3 className="text-xl font-bold text-slate-900 mb-2">
                            Interview Starting...
                        </h3>
                        <p className="text-slate-600">
                            Your first question will appear shortly
                        </p>
                    </div>
                )}

                {messages.map((msg, idx) => (
                    <div
                        key={idx}
                        className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
                    >
                        <div
                            className={`max-w-[75%] rounded-2xl px-5 py-4 ${msg.role === 'user'
                                ? 'bg-gradient-to-r from-blue-600 to-indigo-600 text-white'
                                : 'bg-white border border-slate-200 text-slate-900 shadow-sm'
                                }`}
                        >
                            {msg.feedback && (
                                <div className="mb-3 pb-3 border-b border-blue-200">
                                    <p className="text-sm text-blue-100 italic">{msg.feedback}</p>
                                </div>
                            )}
                            <p className="text-base leading-relaxed whitespace-pre-wrap">{msg.content}</p>
                            <span className={`text-xs mt-2 block ${msg.role === 'user' ? 'text-blue-100' : 'text-slate-500'}`}>
                                {msg.timestamp.toLocaleTimeString()}
                            </span>
                        </div>
                    </div>
                ))}

                {/* Streaming AI Response */}
                {isStreaming && currentMessage && (
                    <div className="flex justify-start">
                        <div className="max-w-[75%] rounded-2xl px-5 py-4 bg-white border border-slate-200 text-slate-900 shadow-sm">
                            <p className="text-base leading-relaxed whitespace-pre-wrap">{currentMessage}</p>
                            <div className="flex items-center gap-2 mt-3">
                                <Loader2 className="w-4 h-4 animate-spin text-blue-600" />
                                <span className="text-xs text-slate-500">AI is typing...</span>
                            </div>
                        </div>
                    </div>
                )}

                {/* Completion Message */}
                {isComplete && (
                    <div className="flex justify-center">
                        <div className="bg-green-50 border border-green-200 rounded-xl px-6 py-4 text-center">
                            <p className="text-green-800 font-medium">
                                🎉 Interview Complete! Redirecting to your report...
                            </p>
                        </div>
                    </div>
                )}

                {/* Error Message */}
                {error && (
                    <div className="flex justify-center">
                        <div className="bg-red-50 border border-red-200 rounded-xl px-6 py-4">
                            <p className="text-sm text-red-800">{error}</p>
                        </div>
                    </div>
                )}

                <div ref={messagesEndRef} />
            </div>

            {/* Input Area */}
            <div className="border-t border-slate-200 p-6 bg-white">
                <div className="flex gap-3 items-end">
                    <Textarea
                        value={inputValue}
                        onChange={(e) => setInputValue(e.target.value)}
                        onKeyDown={handleKeyDown}
                        placeholder="Type your response... (Cmd/Ctrl + Enter to send)"
                        className="flex-1 min-h-[100px] max-h-[200px] resize-none text-base"
                        disabled={isStreaming || isComplete}
                    />
                    <Button
                        onClick={handleSend}
                        disabled={!inputValue.trim() || isStreaming || isComplete}
                        size="lg"
                        className="h-[100px] px-8 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700"
                    >
                        {isStreaming ? (
                            <Loader2 className="w-6 h-6 animate-spin" />
                        ) : (
                            <Send className="w-6 h-6" />
                        )}
                    </Button>
                </div>
                <p className="text-xs text-slate-500 mt-3">
                    Press <kbd className="px-2 py-1 bg-slate-100 border border-slate-300 rounded text-xs font-mono">Cmd</kbd> + <kbd className="px-2 py-1 bg-slate-100 border border-slate-300 rounded text-xs font-mono">Enter</kbd> to send
                </p>
            </div>
        </div>
    );
}
