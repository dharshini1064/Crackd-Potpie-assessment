'use client';

import { Progress } from '@/components/ui/progress';
import { Button } from '@/components/ui/button';
import { Clock, Target, Lightbulb, Pause, StopCircle } from 'lucide-react';
import { useState, useEffect } from 'react';

interface InterviewContextProps {
    sessionId: string;
    totalQuestions: number;
    currentQuestion: number;
    durationMinutes: number;
    interviewType: string;
    onPause: () => void;
    onEnd: () => void;
}

export function InterviewContext({
    totalQuestions,
    currentQuestion,
    durationMinutes,
    interviewType,
    onPause,
    onEnd
}: InterviewContextProps) {
    const [timeRemaining, setTimeRemaining] = useState(durationMinutes * 60);
    const [isPaused, setIsPaused] = useState(false);

    useEffect(() => {
        if (isPaused) return;

        const interval = setInterval(() => {
            setTimeRemaining(prev => Math.max(0, prev - 1));
        }, 1000);

        return () => clearInterval(interval);
    }, [isPaused]);

    const progress = (currentQuestion / totalQuestions) * 100;
    const timeProgress = (1 - timeRemaining / (durationMinutes * 60)) * 100;

    const formatTime = (seconds: number) => {
        const mins = Math.floor(seconds / 60);
        const secs = seconds % 60;
        return `${mins}:${secs.toString().padStart(2, '0')}`;
    };

    const getTip = () => {
        if (interviewType === 'behavioral') {
            return "Remember STAR: Situation, Task, Action, Result. Be specific and quantify your impact!";
        } else if (interviewType === 'system_design') {
            return "Ask clarifying questions about scale and requirements first. Discuss trade-offs!";
        }
        return "Explain concepts clearly, avoid jargon without defining it first.";
    };

    const getTimeColor = () => {
        if (timeRemaining < 300) return 'text-red-600'; // < 5 min
        if (timeRemaining < 600) return 'text-amber-600'; // < 10 min
        return 'text-slate-900';
    };

    return (
        <div className="h-full bg-slate-50 border-l border-slate-200 p-6 space-y-6 overflow-y-auto">
            {/* Timer */}
            <div className="bg-white rounded-xl p-5 shadow-sm border border-slate-200">
                <div className="flex items-center justify-between mb-3">
                    <div className="flex items-center gap-2">
                        <Clock className="w-5 h-5 text-slate-600" />
                        <span className="text-sm font-medium text-slate-700">Time Remaining</span>
                    </div>
                    <span className={`text-3xl font-mono font-bold ${getTimeColor()}`}>
                        {formatTime(timeRemaining)}
                    </span>
                </div>
                <Progress value={timeProgress} className="h-2" />
            </div>

            {/* Progress */}
            <div className="bg-white rounded-xl p-5 shadow-sm border border-slate-200">
                <div className="flex items-center gap-2 mb-3">
                    <Target className="w-5 h-5 text-slate-600" />
                    <span className="text-sm font-medium text-slate-700">Question Progress</span>
                </div>
                <div className="flex items-center justify-between mb-3">
                    <span className="text-sm text-slate-600">
                        Question {currentQuestion} of {totalQuestions}
                    </span>
                    <span className="text-sm font-bold text-slate-900">
                        {Math.round(progress)}%
                    </span>
                </div>
                <Progress value={progress} className="h-2" />
            </div>

            {/* Quick Tip */}
            <div className="bg-gradient-to-br from-blue-50 to-indigo-50 rounded-xl p-5 border border-blue-100">
                <div className="flex items-start gap-3">
                    <Lightbulb className="w-5 h-5 text-blue-600 mt-0.5 flex-shrink-0" />
                    <div>
                        <p className="text-xs font-semibold text-blue-900 mb-2">💡 Quick Tip</p>
                        <p className="text-sm text-blue-800 leading-relaxed">{getTip()}</p>
                    </div>
                </div>
            </div>

            {/* Actions */}
            <div className="space-y-3">
                <Button
                    variant="outline"
                    className="w-full"
                    onClick={() => {
                        setIsPaused(!isPaused);
                        onPause();
                    }}
                >
                    <Pause className="w-4 h-4 mr-2" />
                    {isPaused ? 'Resume' : 'Pause'} Interview
                </Button>
                <Button
                    variant="destructive"
                    className="w-full"
                    onClick={onEnd}
                >
                    <StopCircle className="w-4 h-4 mr-2" />
                    End Interview
                </Button>
            </div>

            {/* Interview Type Badge */}
            <div className="bg-white rounded-xl p-4 shadow-sm border border-slate-200">
                <p className="text-xs font-medium text-slate-700 mb-2">Interview Type</p>
                <p className="text-sm font-bold text-slate-900 capitalize">
                    {interviewType.replace('_', ' ')}
                </p>
            </div>
        </div>
    );
}
