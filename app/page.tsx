'use client';

import Link from 'next/link';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import {
    Brain,
    MessageSquare,
    Network,
    TrendingUp,
    CheckCircle2,
    Star,
    ArrowRight,
    Sparkles
} from 'lucide-react';

export default function HomePage() {
    return (
        <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50">
            {/* Header */}
            <header className="border-b border-slate-200 bg-white/80 backdrop-blur-sm sticky top-0 z-50">
                <div className="container mx-auto px-4 py-4 flex items-center justify-between">
                    <div className="flex items-center gap-2">
                        <div className="w-10 h-10 bg-gradient-to-br from-blue-600 to-indigo-600 rounded-xl flex items-center justify-center">
                            <Brain className="w-6 h-6 text-white" />
                        </div>
                        <span className="text-2xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
                            Crackd
                        </span>
                    </div>
                    <nav className="hidden md:flex items-center gap-6">
                        <Link href="#features" className="text-slate-600 hover:text-slate-900 transition-colors">
                            Features
                        </Link>
                        <Link href="#pricing" className="text-slate-600 hover:text-slate-900 transition-colors">
                            Pricing
                        </Link>
                        <Button variant="outline">Sign In</Button>
                        <Button>Get Started</Button>
                    </nav>
                </div>
            </header>

            {/* Hero Section */}
            <section className="container mx-auto px-4 py-20 text-center">
                <div className="max-w-4xl mx-auto space-y-8">
                    <div className="inline-flex items-center gap-2 px-4 py-2 bg-blue-100 text-blue-700 rounded-full text-sm font-medium">
                        <Sparkles className="w-4 h-4" />
                        AI-Powered Interview Coaching
                    </div>

                    <h1 className="text-5xl md:text-7xl font-bold text-slate-900 leading-tight">
                        Ace Your Next
                        <span className="bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
                            {' '}Tech Interview
                        </span>
                    </h1>

                    <p className="text-xl text-slate-600 max-w-2xl mx-auto">
                        Master behavioral questions, system design, and technical communication with intelligent AI feedback.
                        Practice the STAR method and get personalized coaching 24/7.
                    </p>

                    <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
                        <Link href="/start">
                            <Button size="lg" className="text-lg px-8 py-6 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700">
                                Start Free Interview
                                <ArrowRight className="w-5 h-5 ml-2" />
                            </Button>
                        </Link>
                        <Button size="lg" variant="outline" className="text-lg px-8 py-6">
                            Watch Demo
                        </Button>
                    </div>

                    <div className="flex items-center justify-center gap-8 text-sm text-slate-600">
                        <div className="flex items-center gap-2">
                            <CheckCircle2 className="w-5 h-5 text-green-600" />
                            <span>3 Free Interviews/Month</span>
                        </div>
                        <div className="flex items-center gap-2">
                            <CheckCircle2 className="w-5 h-5 text-green-600" />
                            <span>Instant Feedback</span>
                        </div>
                        <div className="flex items-center gap-2">
                            <CheckCircle2 className="w-5 h-5 text-green-600" />
                            <span>No Credit Card</span>
                        </div>
                    </div>
                </div>
            </section>

            {/* Features Section */}
            <section id="features" className="container mx-auto px-4 py-20">
                <div className="text-center mb-16">
                    <h2 className="text-4xl font-bold text-slate-900 mb-4">
                        Everything You Need to Succeed
                    </h2>
                    <p className="text-xl text-slate-600">
                        Three powerful interview modes designed for software engineers
                    </p>
                </div>

                <div className="grid md:grid-cols-3 gap-8">
                    {/* Behavioral Interview */}
                    <Card className="p-8 hover:shadow-xl transition-shadow border-2 border-transparent hover:border-blue-200">
                        <div className="w-14 h-14 bg-gradient-to-br from-blue-500 to-blue-600 rounded-2xl flex items-center justify-center mb-6">
                            <MessageSquare className="w-7 h-7 text-white" />
                        </div>
                        <h3 className="text-2xl font-bold text-slate-900 mb-3">
                            Behavioral Questions
                        </h3>
                        <p className="text-slate-600 mb-6">
                            Master the STAR method with intelligent follow-up questions. Practice leadership, conflict resolution, and technical challenges.
                        </p>
                        <ul className="space-y-3">
                            {[
                                'STAR method coaching',
                                'Intelligent follow-ups',
                                'Real FAANG questions',
                                'Detailed feedback'
                            ].map((item, idx) => (
                                <li key={idx} className="flex items-center gap-2 text-slate-700">
                                    <CheckCircle2 className="w-5 h-5 text-green-600 flex-shrink-0" />
                                    <span>{item}</span>
                                </li>
                            ))}
                        </ul>
                    </Card>

                    {/* System Design */}
                    <Card className="p-8 hover:shadow-xl transition-shadow border-2 border-transparent hover:border-indigo-200">
                        <div className="w-14 h-14 bg-gradient-to-br from-indigo-500 to-indigo-600 rounded-2xl flex items-center justify-center mb-6">
                            <Network className="w-7 h-7 text-white" />
                        </div>
                        <h3 className="text-2xl font-bold text-slate-900 mb-3">
                            System Design
                        </h3>
                        <p className="text-slate-600 mb-6">
                            Practice designing scalable systems with AI that probes your architecture decisions and trade-off analysis.
                        </p>
                        <ul className="space-y-3">
                            {[
                                'Real-world problems',
                                'Trade-off analysis',
                                'Scalability coaching',
                                'Component breakdown'
                            ].map((item, idx) => (
                                <li key={idx} className="flex items-center gap-2 text-slate-700">
                                    <CheckCircle2 className="w-5 h-5 text-green-600 flex-shrink-0" />
                                    <span>{item}</span>
                                </li>
                            ))}
                        </ul>
                    </Card>

                    {/* Technical Communication */}
                    <Card className="p-8 hover:shadow-xl transition-shadow border-2 border-transparent hover:border-purple-200">
                        <div className="w-14 h-14 bg-gradient-to-br from-purple-500 to-purple-600 rounded-2xl flex items-center justify-center mb-6">
                            <TrendingUp className="w-7 h-7 text-white" />
                        </div>
                        <h3 className="text-2xl font-bold text-slate-900 mb-3">
                            Technical Communication
                        </h3>
                        <p className="text-slate-600 mb-6">
                            Learn to explain complex concepts clearly. Practice communicating with non-technical stakeholders.
                        </p>
                        <ul className="space-y-3">
                            {[
                                'Clear explanations',
                                'Avoid jargon',
                                'Use analogies',
                                'PM-level communication'
                            ].map((item, idx) => (
                                <li key={idx} className="flex items-center gap-2 text-slate-700">
                                    <CheckCircle2 className="w-5 h-5 text-green-600 flex-shrink-0" />
                                    <span>{item}</span>
                                </li>
                            ))}
                        </ul>
                    </Card>
                </div>
            </section>

            {/* How It Works */}
            <section className="container mx-auto px-4 py-20 bg-white rounded-3xl my-20">
                <div className="text-center mb-16">
                    <h2 className="text-4xl font-bold text-slate-900 mb-4">
                        How It Works
                    </h2>
                    <p className="text-xl text-slate-600">
                        Start practicing in 3 simple steps
                    </p>
                </div>

                <div className="grid md:grid-cols-3 gap-12 max-w-5xl mx-auto">
                    {[
                        {
                            step: '1',
                            title: 'Choose Your Interview Type',
                            description: 'Select behavioral, system design, or technical communication. Pick your experience level and focus areas.',
                            icon: Brain
                        },
                        {
                            step: '2',
                            title: 'Practice with AI',
                            description: 'Answer questions and get intelligent follow-ups. The AI adapts to your responses in real-time.',
                            icon: MessageSquare
                        },
                        {
                            step: '3',
                            title: 'Get Detailed Feedback',
                            description: 'Receive a comprehensive report with scores, strengths, improvements, and actionable recommendations.',
                            icon: Star
                        }
                    ].map((item, idx) => (
                        <div key={idx} className="text-center">
                            <div className="w-16 h-16 bg-gradient-to-br from-blue-600 to-indigo-600 rounded-2xl flex items-center justify-center mx-auto mb-6">
                                <item.icon className="w-8 h-8 text-white" />
                            </div>
                            <div className="text-4xl font-bold text-blue-600 mb-3">
                                {item.step}
                            </div>
                            <h3 className="text-xl font-bold text-slate-900 mb-3">
                                {item.title}
                            </h3>
                            <p className="text-slate-600">
                                {item.description}
                            </p>
                        </div>
                    ))}
                </div>
            </section>

            {/* CTA Section */}
            <section className="container mx-auto px-4 py-20">
                <Card className="bg-gradient-to-br from-blue-600 to-indigo-600 p-12 text-center text-white">
                    <h2 className="text-4xl font-bold mb-4">
                        Ready to Ace Your Interview?
                    </h2>
                    <p className="text-xl mb-8 text-blue-100">
                        Join thousands of engineers who've improved their interview skills with Crackd
                    </p>
                    <Link href="/start">
                        <Button size="lg" variant="secondary" className="text-lg px-8 py-6">
                            Start Your First Interview Free
                            <ArrowRight className="w-5 h-5 ml-2" />
                        </Button>
                    </Link>
                </Card>
            </section>

            {/* Footer */}
            <footer className="border-t border-slate-200 bg-white py-12">
                <div className="container mx-auto px-4 text-center text-slate-600">
                    <p>&copy; 2026 Crackd. All rights reserved.</p>
                </div>
            </footer>
        </div>
    );
}
