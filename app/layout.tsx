import type { Metadata } from 'next'
import { Inter } from 'next/font/google'
import './globals.css'

const inter = Inter({ subsets: ['latin'] })

export const metadata: Metadata = {
    title: 'Crackd - AI-Powered Mock Interview Platform for Software Engineers',
    description: 'Master behavioral questions, system design, and technical communication with AI-powered mock interviews. Practice STAR method, get instant feedback, and ace your next tech interview.',
    keywords: 'tech interview, mock interview, behavioral questions, system design, STAR method, software engineer, coding interview, interview prep',
}

export default function RootLayout({
    children,
}: {
    children: React.ReactNode
}) {
    return (
        <html lang="en">
            <body className={inter.className}>{children}</body>
        </html>
    )
}
