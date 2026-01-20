'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';
import {
    Download,
    Share2,
    RotateCcw,
    TrendingUp,
    TrendingDown,
    Brain,
    CheckCircle2,
    AlertCircle,
    ArrowRight,
    Sparkles
} from 'lucide-react';
import {
    RadarChart,
    PolarGrid,
    PolarAngleAxis,
    Radar,
    ResponsiveContainer,
    LineChart,
    Line,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip
} from 'recharts';

export default function ReportPage({ params }: { params: { sessionId: string } }) {
    const [report, setReport] = useState<any>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchReport();
    }, []);

    const fetchReport = async () => {
        try {
            const res = await fetch(`/api/interviews/${params.sessionId}/report`);
            const data = await res.json();
            setReport(data);
        } catch (error) {
            console.error('Failed to fetch report:', error);
        } finally {
            setLoading(false);
        }
    };

    if (loading) {
        return (
            <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-slate-50 to-slate-100">
                <div className="text-center">
                    <div className="w-20 h-20 bg-gradient-to-br from-blue-600 to-indigo-600 rounded-3xl flex items-center justify-center mx-auto mb-6 animate-pulse">
                        <Brain className="w-12 h-12 text-white" />
                    </div>
                    <h2 className="text-2xl font-bold text-slate-900 mb-2">Generating Your Report</h2>
                    <p className="text-slate-600">Analyzing your performance...</p>
                </div>
            </div>
        );
    }

    if (!report) {
        return (
            <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-slate-50 to-slate-100">
                <Card className="p-8 text-center">
                    <AlertCircle className="w-16 h-16 text-red-500 mx-auto mb-4" />
                    <h2 className="text-2xl font-bold text-slate-900 mb-2">Report Not Found</h2>
                    <p className="text-slate-600 mb-6">We couldn't find a report for this session.</p>
                    <Link href="/start">
                        <Button>Start New Interview</Button>
                    </Link>
                </Card>
            </div>
        );
    }

    const radarData = [
        { skill: 'Completeness', score: report.average_completeness },
        { skill: 'Clarity', score: report.average_clarity },
        { skill: 'Technical Depth', score: report.average_technical_depth },
        { skill: 'Structure', score: report.star_method_score || 7 },
        { skill: 'Communication', score: (report.average_clarity + report.average_completeness) / 2 },
    ];

    const getScoreColor = (score: number) => {
        if (score >= 8.5) return 'from-green-500 to-emerald-600';
        if (score >= 6.5) return 'from-blue-500 to-indigo-600';
        return 'from-amber-500 to-orange-600';
    };

    const getPerformanceBadge = (level: string) => {
        const badges = {
            'Excellent': { color: 'bg-green-100 text-green-800 border-green-200', icon: '🌟' },
            'Good': { color: 'bg-blue-100 text-blue-800 border-blue-200', icon: '👍' },
            'Needs Work': { color: 'bg-amber-100 text-amber-800 border-amber-200', icon: '📚' }
        };
        return badges[level as keyof typeof badges] || badges['Good'];
    };

    const badge = getPerformanceBadge(report.performance_level);

    return (
        <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50 py-12 px-4">
            <div className="max-w-5xl mx-auto space-y-8">
                {/* Header */}
                <div className="text-center">
                    <div className="inline-flex items-center gap-2 px-4 py-2 bg-white rounded-full shadow-sm mb-4">
                        <Brain className="w-5 h-5 text-blue-600" />
                        <span className="font-semibold text-slate-900">TechInterviewAI</span>
                    </div>
                    <h1 className="text-5xl font-bold text-slate-900 mb-3">
                        Interview Complete! 🎉
                    </h1>
                    <p className="text-xl text-slate-600 max-w-2xl mx-auto">
                        {report.executive_summary}
                    </p>
                </div>

                {/* Overall Score Card */}
                <Card className={`p-10 bg-gradient-to-br ${getScoreColor(report.overall_score)} border-2 shadow-xl`}>
                    <div className="text-center text-white">
                        <div className={`inline-flex items-center gap-2 px-4 py-2 ${badge.color} rounded-full mb-4`}>
                            <span className="text-2xl">{badge.icon}</span>
                            <span className="font-bold">{report.performance_level}</span>
                        </div>
                        <div className="text-7xl font-bold mb-3">
                            {report.overall_score.toFixed(1)}
                            <span className="text-4xl opacity-90">/10</span>
                        </div>
                        <p className="text-xl opacity-90">Overall Performance Score</p>
                    </div>
                </Card>

                {/* Action Buttons */}
                <div className="flex flex-wrap gap-4 justify-center">
                    <Button size="lg" variant="outline" className="bg-white">
                        <Download className="w-5 h-5 mr-2" />
                        Download Report
                    </Button>
                    <Button size="lg" variant="outline" className="bg-white">
                        <Share2 className="w-5 h-5 mr-2" />
                        Share Results
                    </Button>
                    <Link href="/start">
                        <Button size="lg" className="bg-gradient-to-r from-blue-600 to-indigo-600">
                            <RotateCcw className="w-5 h-5 mr-2" />
                            Practice Again
                        </Button>
                    </Link>
                </div>

                {/* Skills Breakdown */}
                <Card className="p-8 bg-white shadow-lg">
                    <h2 className="text-2xl font-bold text-slate-900 mb-6 flex items-center gap-2">
                        <Sparkles className="w-6 h-6 text-blue-600" />
                        Skills Breakdown
                    </h2>
                    <ResponsiveContainer width="100%" height={350}>
                        <RadarChart data={radarData}>
                            <PolarGrid stroke="#e2e8f0" />
                            <PolarAngleAxis
                                dataKey="skill"
                                tick={{ fill: '#475569', fontSize: 14, fontWeight: 500 }}
                            />
                            <Radar
                                name="Your Score"
                                dataKey="score"
                                stroke="#3b82f6"
                                fill="#3b82f6"
                                fillOpacity={0.6}
                                strokeWidth={2}
                            />
                        </RadarChart>
                    </ResponsiveContainer>

                    {/* Score Bars */}
                    <div className="mt-8 space-y-4">
                        {radarData.map((item, idx) => (
                            <div key={idx}>
                                <div className="flex items-center justify-between mb-2">
                                    <span className="text-sm font-medium text-slate-700">{item.skill}</span>
                                    <span className="text-sm font-bold text-slate-900">{item.score.toFixed(1)}/10</span>
                                </div>
                                <Progress value={item.score * 10} className="h-2" />
                            </div>
                        ))}
                    </div>
                </Card>

                {/* Strengths */}
                <Card className="p-8 bg-white shadow-lg">
                    <h2 className="text-2xl font-bold text-slate-900 mb-6 flex items-center gap-2">
                        <TrendingUp className="w-6 h-6 text-green-600" />
                        Top Strengths
                    </h2>
                    <div className="space-y-4">
                        {report.top_strengths.map((strength: string, idx: number) => (
                            <div key={idx} className="flex gap-4 p-4 bg-green-50 rounded-xl border border-green-100">
                                <div className="flex-shrink-0 w-8 h-8 rounded-full bg-green-500 text-white flex items-center justify-center font-bold">
                                    {idx + 1}
                                </div>
                                <p className="text-slate-800 flex-1 leading-relaxed">{strength}</p>
                            </div>
                        ))}
                    </div>
                </Card>

                {/* Areas for Improvement */}
                <Card className="p-8 bg-white shadow-lg">
                    <h2 className="text-2xl font-bold text-slate-900 mb-6 flex items-center gap-2">
                        <TrendingDown className="w-6 h-6 text-amber-600" />
                        Areas for Improvement
                    </h2>
                    <div className="space-y-4">
                        {report.key_improvements.map((improvement: string, idx: number) => (
                            <div key={idx} className="flex gap-4 p-4 bg-amber-50 rounded-xl border border-amber-100">
                                <div className="flex-shrink-0 w-8 h-8 rounded-full bg-amber-500 text-white flex items-center justify-center font-bold">
                                    {idx + 1}
                                </div>
                                <p className="text-slate-800 flex-1 leading-relaxed">{improvement}</p>
                            </div>
                        ))}
                    </div>
                </Card>

                {/* Actionable Recommendations */}
                <Card className="p-8 bg-white shadow-lg">
                    <h2 className="text-2xl font-bold text-slate-900 mb-6">
                        📋 Actionable Recommendations
                    </h2>
                    <div className="space-y-6">
                        {report.recommendations.map((rec: any, idx: number) => (
                            <div key={idx} className="border-l-4 border-blue-500 pl-6 py-2">
                                <div className="flex items-center gap-2 mb-2">
                                    <span className={`px-3 py-1 rounded-full text-xs font-bold ${rec.priority === 'high' ? 'bg-red-100 text-red-700' :
                                            rec.priority === 'medium' ? 'bg-amber-100 text-amber-700' :
                                                'bg-blue-100 text-blue-700'
                                        }`}>
                                        {rec.priority.toUpperCase()} PRIORITY
                                    </span>
                                    <span className="text-sm font-semibold text-slate-600">{rec.area}</span>
                                </div>
                                <h3 className="text-lg font-bold text-slate-900 mb-2">{rec.specific_action}</h3>
                                <p className="text-slate-700 mb-3">{rec.why_it_matters}</p>
                                {rec.resources && rec.resources.length > 0 && (
                                    <div className="flex flex-wrap gap-2">
                                        {rec.resources.map((resource: string, ridx: number) => (
                                            <a
                                                key={ridx}
                                                href={resource}
                                                target="_blank"
                                                rel="noopener noreferrer"
                                                className="text-sm text-blue-600 hover:text-blue-700 underline"
                                            >
                                                Resource {ridx + 1}
                                            </a>
                                        ))}
                                    </div>
                                )}
                            </div>
                        ))}
                    </div>
                </Card>

                {/* Question Breakdown */}
                <Card className="p-8 bg-white shadow-lg">
                    <h2 className="text-2xl font-bold text-slate-900 mb-6">
                        Question-by-Question Analysis
                    </h2>
                    <div className="space-y-6">
                        {report.question_breakdown.map((q: any, idx: number) => (
                            <details key={idx} className="group">
                                <summary className="cursor-pointer p-5 bg-slate-50 rounded-xl hover:bg-slate-100 transition-colors border border-slate-200">
                                    <div className="flex items-center justify-between">
                                        <div className="flex-1">
                                            <span className="font-bold text-slate-900">Question {idx + 1}</span>
                                            <p className="text-sm text-slate-600 mt-1 line-clamp-1">{q.question_text}</p>
                                        </div>
                                        <div className="flex items-center gap-4">
                                            <span className="text-sm font-semibold text-slate-600">
                                                Score: {((q.scores.completeness + q.scores.clarity + q.scores.depth) / 3).toFixed(1)}/10
                                            </span>
                                            <svg className="w-5 h-5 text-slate-400 transition-transform group-open:rotate-180" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                                            </svg>
                                        </div>
                                    </div>
                                </summary>
                                <div className="p-6 space-y-4 bg-white border-x border-b border-slate-200 rounded-b-xl">
                                    <div>
                                        <h4 className="font-semibold text-slate-900 mb-2">Question</h4>
                                        <p className="text-slate-700">{q.question_text}</p>
                                    </div>

                                    <div className="grid grid-cols-3 gap-4">
                                        <div>
                                            <p className="text-sm text-slate-600 mb-1">Completeness</p>
                                            <div className="flex items-center gap-2">
                                                <Progress value={q.scores.completeness * 10} className="h-2 flex-1" />
                                                <span className="text-sm font-bold text-slate-900">{q.scores.completeness}/10</span>
                                            </div>
                                        </div>
                                        <div>
                                            <p className="text-sm text-slate-600 mb-1">Clarity</p>
                                            <div className="flex items-center gap-2">
                                                <Progress value={q.scores.clarity * 10} className="h-2 flex-1" />
                                                <span className="text-sm font-bold text-slate-900">{q.scores.clarity}/10</span>
                                            </div>
                                        </div>
                                        <div>
                                            <p className="text-sm text-slate-600 mb-1">Depth</p>
                                            <div className="flex items-center gap-2">
                                                <Progress value={q.scores.depth * 10} className="h-2 flex-1" />
                                                <span className="text-sm font-bold text-slate-900">{q.scores.depth}/10</span>
                                            </div>
                                        </div>
                                    </div>

                                    <div>
                                        <h4 className="font-semibold text-slate-900 mb-2 flex items-center gap-2">
                                            <CheckCircle2 className="w-4 h-4 text-green-600" />
                                            Strengths
                                        </h4>
                                        <ul className="space-y-1">
                                            {q.strengths.map((s: string, sidx: number) => (
                                                <li key={sidx} className="text-slate-700 text-sm">• {s}</li>
                                            ))}
                                        </ul>
                                    </div>

                                    <div>
                                        <h4 className="font-semibold text-slate-900 mb-2 flex items-center gap-2">
                                            <AlertCircle className="w-4 h-4 text-amber-600" />
                                            Improvements
                                        </h4>
                                        <ul className="space-y-1">
                                            {q.improvements.map((i: string, iidx: number) => (
                                                <li key={iidx} className="text-slate-700 text-sm">• {i}</li>
                                            ))}
                                        </ul>
                                    </div>
                                </div>
                            </details>
                        ))}
                    </div>
                </Card>

                {/* Motivational Message */}
                <Card className="p-8 bg-gradient-to-br from-blue-600 to-indigo-600 text-white text-center shadow-xl">
                    <h2 className="text-3xl font-bold mb-4">Keep Going! 💪</h2>
                    <p className="text-xl text-blue-100 mb-6 leading-relaxed">
                        {report.motivational_message}
                    </p>
                    <Link href="/start">
                        <Button size="lg" variant="secondary" className="text-lg px-8">
                            Start Another Interview
                            <ArrowRight className="w-5 h-5 ml-2" />
                        </Button>
                    </Link>
                </Card>
            </div>
        </div>
    );
}
