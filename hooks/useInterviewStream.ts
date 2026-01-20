import { useState, useCallback, useEffect } from 'react';

interface StreamMessage {
    type: 'token' | 'feedback' | 'question_start' | 'question_end' | 'transition' | 'complete' | 'error' | 'progress';
    content?: string;
    message?: string;
    data?: any;
}

export function useInterviewStream(sessionId: string) {
    const [currentMessage, setCurrentMessage] = useState('');
    const [isStreaming, setIsStreaming] = useState(false);
    const [isComplete, setIsComplete] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [currentFeedback, setCurrentFeedback] = useState<string | null>(null);

    const sendResponse = useCallback(async (userResponse: string) => {
        setIsStreaming(true);
        setCurrentMessage('');
        setError(null);
        setCurrentFeedback(null);

        try {
            const response = await fetch(`/api/interviews/${sessionId}/respond`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ user_response: userResponse })
            });

            if (!response.ok) throw new Error('Failed to send response');

            const reader = response.body?.getReader();
            const decoder = new TextDecoder();

            if (!reader) throw new Error('No reader available');

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;

                const chunk = decoder.decode(value);
                const lines = chunk.split('\n');

                for (const line of lines) {
                    if (line.startsWith('data: ')) {
                        try {
                            const data = JSON.parse(line.slice(6)) as StreamMessage;

                            switch (data.type) {
                                case 'token':
                                    setCurrentMessage(prev => prev + data.content);
                                    break;

                                case 'feedback':
                                    setCurrentFeedback(data.content || null);
                                    break;

                                case 'transition':
                                    setCurrentMessage(data.content || '');
                                    break;

                                case 'question_start':
                                    setCurrentMessage('');
                                    break;

                                case 'question_end':
                                    setIsStreaming(false);
                                    break;

                                case 'complete':
                                    setIsComplete(true);
                                    setIsStreaming(false);
                                    setCurrentMessage(data.message || 'Interview complete!');
                                    break;

                                case 'error':
                                    setError(data.content || data.message || 'An error occurred');
                                    setIsStreaming(false);
                                    break;

                                case 'progress':
                                    // Handle progress updates if needed
                                    break;
                            }
                        } catch (e) {
                            console.error('Failed to parse SSE message:', e);
                        }
                    }
                }
            }
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Unknown error');
            setIsStreaming(false);
        }
    }, [sessionId]);

    return {
        currentMessage,
        isStreaming,
        isComplete,
        error,
        currentFeedback,
        sendResponse
    };
}
