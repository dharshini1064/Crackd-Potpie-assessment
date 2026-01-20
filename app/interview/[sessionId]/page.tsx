'use client';

import { useState, useRef, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { InterviewChat } from '@/components/InterviewChat';
import { InterviewContext } from '@/components/InterviewContext';
import { Brain } from 'lucide-react';

export default function InterviewPage({ params }: { params: { sessionId: string } }) {
    const router = useRouter();
    const [sessionData, setSessionData] = useState<any>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        // In production, fetch session data from API
        // For now, simulate session data
        setTimeout(() => {
            setSessionData({
                sessionId: params.sessionId,
                interviewType: 'behavioral',
                experienceLevel: 'mid',
                durationMinutes: 30,
                totalQuestions: 5,
                currentQuestion: 1
            });
            setLoading(false);
        }, 500);
    }, [params.sessionId]);

    const handlePause = () => {
        console.log('Interview paused');
    };

    const handleEnd = () => {
        if (confirm('Are you sure you want to end the interview? You will receive a report based on your current progress.')) {
            router.push(`/report/${params.sessionId}`);
        }
    };

    if (loading) {
        return (
            <div className="h-screen flex items-center justify-center bg-slate-50">
                <div className="text-center">
                    <div className="w-16 h-16 bg-gradient-to-br from-blue-600 to-indigo-600 rounded-2xl flex items-center justify-center mx-auto mb-4 animate-pulse">
                        <Brain className="w-10 h-10 text-white" />
                    </div>
                    <p className="text-slate-600">Loading interview...</p>
                </div>
            </div>
        );
    }

    return (
        <div className="h-screen flex flex-col bg-slate-50">
            {/* Header */}
            <header className="border-b border-slate-200 bg-white px-6 py-4">
                <div className="flex items-center gap-2">
                    <div className="w-10 h-10 bg-gradient-to-br from-blue-600 to-indigo-600 rounded-xl flex items-center justify-center">
                        <Brain className="w-6 h-6 text-white" />
                    </div>
                    <div>
                        <h1 className="text-lg font-bold text-slate-900">TechInterviewAI</h1>
                        <p className="text-sm text-slate-600 capitalize">
                            {sessionData.interviewType.replace('_', ' ')} Interview
                        </p>
                    </div>
                </div>
            </header>

            {/* Main Content */}
            <div className="flex-1 flex overflow-hidden">
                {/* Chat Area */}
                <div className="flex-1 flex flex-col">
                    <InterviewChat sessionId={params.sessionId} />
                </div>

                {/* Context Panel */}
                <div className="w-80 hidden lg:block">
                    <InterviewContext
                        sessionId={params.sessionId}
                        totalQuestions={sessionData.totalQuestions}
                        currentQuestion={sessionData.currentQuestion}
                        durationMinutes={sessionData.durationMinutes}
                        interviewType={sessionData.interviewType}
                        onPause={handlePause}
                        onEnd={handleEnd}
                    />
                </div>
            </div>
        </div>
    );
}
