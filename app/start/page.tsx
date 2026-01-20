'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Label } from '@/components/ui/label';
import { RadioGroup, RadioGroupItem } from '@/components/ui/radio-group';
import { Checkbox } from '@/components/ui/checkbox';
import {
    Brain,
    MessageSquare,
    Network,
    TrendingUp,
    ArrowRight,
    Clock
} from 'lucide-react';

const INTERVIEW_TYPES = [
    {
        id: 'behavioral',
        name: 'Behavioral Interview',
        description: 'Practice STAR method with intelligent follow-ups',
        icon: MessageSquare,
        color: 'from-blue-500 to-blue-600'
    },
    {
        id: 'system_design',
        name: 'System Design',
        description: 'Design scalable systems with trade-off analysis',
        icon: Network,
        color: 'from-indigo-500 to-indigo-600'
    },
    {
        id: 'technical_communication',
        name: 'Technical Communication',
        description: 'Explain complex concepts clearly',
        icon: TrendingUp,
        color: 'from-purple-500 to-purple-600'
    }
];

const EXPERIENCE_LEVELS = [
    { id: 'junior', name: 'Junior (0-2 years)', description: 'Entry-level questions' },
    { id: 'mid', name: 'Mid-Level (3-5 years)', description: 'Intermediate complexity' },
    { id: 'senior', name: 'Senior (6+ years)', description: 'Advanced scenarios' }
];

const FOCUS_AREAS = {
    behavioral: [
        'Leadership',
        'Conflict Resolution',
        'Technical Challenges',
        'Teamwork',
        'Failure & Learning'
    ],
    system_design: [
        'Scalability',
        'Reliability',
        'Data Modeling',
        'Architecture Patterns'
    ],
    technical_communication: [
        'Explaining to Non-Technical',
        'Architecture Decisions',
        'Technology Comparisons'
    ]
};

const DURATIONS = [
    { value: 15, label: '15 minutes', description: 'Quick practice' },
    { value: 30, label: '30 minutes', description: 'Standard interview' },
    { value: 45, label: '45 minutes', description: 'Deep dive' }
];

export default function StartPage() {
    const router = useRouter();
    const [interviewType, setInterviewType] = useState('behavioral');
    const [experienceLevel, setExperienceLevel] = useState('mid');
    const [focusAreas, setFocusAreas] = useState<string[]>([]);
    const [duration, setDuration] = useState(30);
    const [loading, setLoading] = useState(false);

    const handleStart = async () => {
        setLoading(true);

        try {
            const response = await fetch('/api/interviews/create', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    user_id: 'demo-user', // In production, get from auth
                    interview_type: interviewType,
                    experience_level: experienceLevel,
                    focus_areas: focusAreas,
                    duration_minutes: duration
                })
            });

            const data = await response.json();

            if (data.session_id) {
                // Save session data to localStorage for the interview page
                localStorage.setItem(`interview_${data.session_id}`, JSON.stringify(data));
                router.push(`/interview/${data.session_id}`);
            }
        } catch (error) {
            console.error('Failed to create interview:', error);
            alert('Failed to start interview. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    const toggleFocusArea = (area: string) => {
        setFocusAreas(prev =>
            prev.includes(area)
                ? prev.filter(a => a !== area)
                : [...prev, area]
        );
    };

    return (
        <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50 py-12 px-4">
            <div className="max-w-4xl mx-auto">
                {/* Header */}
                <div className="text-center mb-12">
                    <div className="flex items-center justify-center gap-2 mb-4">
                        <div className="w-12 h-12 bg-gradient-to-br from-blue-600 to-indigo-600 rounded-xl flex items-center justify-center">
                            <Brain className="w-7 h-7 text-white" />
                        </div>
                        <span className="text-3xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
                            TechInterviewAI
                        </span>
                    </div>
                    <h1 className="text-4xl font-bold text-slate-900 mb-3">
                        Start Your Mock Interview
                    </h1>
                    <p className="text-lg text-slate-600">
                        Customize your practice session to match your goals
                    </p>
                </div>

                <div className="space-y-8">
                    {/* Interview Type */}
                    <Card className="p-6">
                        <h2 className="text-xl font-bold text-slate-900 mb-4">
                            1. Choose Interview Type
                        </h2>
                        <div className="grid md:grid-cols-3 gap-4">
                            {INTERVIEW_TYPES.map((type) => (
                                <button
                                    key={type.id}
                                    onClick={() => setInterviewType(type.id)}
                                    className={`p-6 rounded-xl border-2 transition-all text-left ${interviewType === type.id
                                        ? 'border-blue-500 bg-blue-50'
                                        : 'border-slate-200 hover:border-slate-300'
                                        }`}
                                >
                                    <div className={`w-12 h-12 bg-gradient-to-br ${type.color} rounded-xl flex items-center justify-center mb-4`}>
                                        <type.icon className="w-6 h-6 text-white" />
                                    </div>
                                    <h3 className="font-bold text-slate-900 mb-2">{type.name}</h3>
                                    <p className="text-sm text-slate-600">{type.description}</p>
                                </button>
                            ))}
                        </div>
                    </Card>

                    {/* Experience Level */}
                    <Card className="p-6">
                        <h2 className="text-xl font-bold text-slate-900 mb-4">
                            2. Select Experience Level
                        </h2>
                        <RadioGroup value={experienceLevel} onValueChange={setExperienceLevel}>
                            <div className="space-y-3">
                                {EXPERIENCE_LEVELS.map((level) => (
                                    <div key={level.id} className="flex items-center space-x-3 p-4 rounded-lg border border-slate-200 hover:bg-slate-50 transition-colors">
                                        <RadioGroupItem value={level.id} id={level.id} />
                                        <Label htmlFor={level.id} className="flex-1 cursor-pointer">
                                            <div className="font-medium text-slate-900">{level.name}</div>
                                            <div className="text-sm text-slate-600">{level.description}</div>
                                        </Label>
                                    </div>
                                ))}
                            </div>
                        </RadioGroup>
                    </Card>

                    {/* Focus Areas */}
                    <Card className="p-6">
                        <h2 className="text-xl font-bold text-slate-900 mb-2">
                            3. Focus Areas (Optional)
                        </h2>
                        <p className="text-sm text-slate-600 mb-4">
                            Select specific areas you want to practice
                        </p>
                        <div className="grid md:grid-cols-2 gap-3">
                            {FOCUS_AREAS[interviewType as keyof typeof FOCUS_AREAS]?.map((area) => (
                                <div key={area} className="flex items-center space-x-3 p-3 rounded-lg border border-slate-200 hover:bg-slate-50 transition-colors">
                                    <Checkbox
                                        id={area}
                                        checked={focusAreas.includes(area)}
                                        onCheckedChange={() => toggleFocusArea(area)}
                                    />
                                    <Label htmlFor={area} className="cursor-pointer text-slate-700">
                                        {area}
                                    </Label>
                                </div>
                            ))}
                        </div>
                    </Card>

                    {/* Duration */}
                    <Card className="p-6">
                        <h2 className="text-xl font-bold text-slate-900 mb-4">
                            4. Interview Duration
                        </h2>
                        <div className="grid md:grid-cols-3 gap-4">
                            {DURATIONS.map((d) => (
                                <button
                                    key={d.value}
                                    onClick={() => setDuration(d.value)}
                                    className={`p-4 rounded-xl border-2 transition-all ${duration === d.value
                                        ? 'border-blue-500 bg-blue-50'
                                        : 'border-slate-200 hover:border-slate-300'
                                        }`}
                                >
                                    <Clock className={`w-6 h-6 mb-2 ${duration === d.value ? 'text-blue-600' : 'text-slate-400'}`} />
                                    <div className="font-bold text-slate-900">{d.label}</div>
                                    <div className="text-sm text-slate-600">{d.description}</div>
                                </button>
                            ))}
                        </div>
                    </Card>

                    {/* Start Button */}
                    <div className="flex justify-center">
                        <Button
                            size="lg"
                            onClick={handleStart}
                            disabled={loading}
                            className="text-lg px-12 py-6 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700"
                        >
                            {loading ? 'Starting Interview...' : 'Start Interview'}
                            <ArrowRight className="w-5 h-5 ml-2" />
                        </Button>
                    </div>
                </div>
            </div>
        </div>
    );
}
