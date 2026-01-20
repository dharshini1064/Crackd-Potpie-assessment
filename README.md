# Crackd-Potpie-assessment

> AI-powered mock interview platform for software engineers

**Crackd** is a comprehensive interview preparation platform that helps software engineers practice and master behavioral questions, system design, and technical communication through intelligent AI coaching.

![Crackd](https://img.shields.io/badge/version-1.0.0-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Next.js](https://img.shields.io/badge/Next.js-14-black.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-Python-green.svg)

## ✨ Features

### 🎤 Three Interview Modes
- **Behavioral Interview**: Master the STAR method with intelligent follow-up questions
- **System Design**: Practice designing scalable systems with AI-guided probing
- **Technical Communication**: Learn to explain complex concepts clearly

### 🤖 AI-Powered Coaching
- Real-time intelligent feedback
- Contextual follow-up questions based on YOUR specific answers
- Personalized recommendations
- Comprehensive performance reports

### 📊 Detailed Analytics
- Performance scoring across multiple dimensions
- Strengths and improvement areas
- Question-by-question analysis
- Visual radar charts and metrics

## 🚀 Quick Start

### Prerequisites
- Node.js 18+ 
- Python 3.10+
- OpenRouter API key ([Get one free](https://openrouter.ai/))

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/dharshini1064/Crackd-Potpie-assessment.git
cd Crackd-Potpie-assessment
```

2. **Install dependencies**
```bash
# Frontend
npm install

# Backend
cd backend
pip install -r requirements_simple.txt
```

3. **Configure environment**
```bash
cp .env.example .env
```

Edit `.env` and add your OpenRouter API key:
```env
OPENROUTER_API_KEY=your_api_key_here
NEXT_PUBLIC_API_URL=http://localhost:8000
```

4. **Start the application**

**Option 1: Using the start script (Windows)**
```bash
.\start.bat
```

**Option 2: Manual start**
```bash
# Terminal 1 - Backend
cd backend
python -m uvicorn main_simple:app --reload --port 8000

# Terminal 2 - Frontend
npm run dev
```

5. **Open your browser**
```
http://localhost:3000
```

## 🏗️ Tech Stack

### Frontend
- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: TailwindCSS
- **UI Components**: Radix UI
- **Charts**: Recharts
- **Icons**: Lucide React

### Backend
- **Framework**: FastAPI (Python)
- **AI**: OpenRouter API (Gemini Flash 1.5)
- **Streaming**: Server-Sent Events (SSE)
- **Validation**: Pydantic

## 📁 Project Structure

```
crackd/
├── app/                    # Next.js pages
│   ├── page.tsx           # Landing page
│   ├── start/             # Interview setup
│   ├── interview/         # Interview interface
│   └── report/            # Results page
├── components/            # React components
│   ├── ui/               # UI primitives
│   ├── InterviewChat.tsx # Chat interface
│   └── InterviewContext.tsx
├── hooks/                # Custom React hooks
├── backend/              # FastAPI backend
│   ├── main_simple.py   # API endpoints
│   └── agents/          # AI logic
└── public/              # Static assets
```

## 🎯 Usage

1. **Start an Interview**
   - Choose interview type (Behavioral/System Design/Technical Communication)
   - Select experience level (Junior/Mid/Senior)
   - Set duration (15/30/45 minutes)

2. **Practice**
   - Answer AI-generated questions
   - Receive intelligent follow-ups that reference YOUR specific answers
   - Get real-time contextual feedback

3. **Review Report**
   - View overall performance score
   - Analyze skills breakdown
   - Read detailed recommendations
   - Review question-by-question feedback

## 🔑 Key Features

### Contextual AI Understanding
Unlike other platforms, Crackd's AI actually **listens** to your answers:
- Mentions specific details from YOUR responses
- Asks follow-ups based on what YOU said
- Provides feedback tailored to YOUR experience
- No hardcoded questions after the first one

### Example Flow
**Q1**: "Tell me about a time you had to make a technical decision with incomplete information."

**Your Answer**: "I implemented a CI/CD pipeline using GitHub Actions that reduced deployment time from 2 hours to 5 minutes."

**AI Response**: 
> **Feedback:** Great! You mentioned reducing deployment time from 2 hours to 5 minutes with GitHub Actions. However, you didn't explain the Situation (why was this needed?) or Task (what was your role?).
>
> **Follow-up:** Can you describe what problem led to this decision and what constraints you faced?

The AI **remembers and references** your specific details!

## 🔑 API Endpoints

### Create Interview Session
```http
POST /api/interviews/create
Content-Type: application/json

{
  "user_id": "string",
  "interview_type": "behavioral" | "system_design" | "technical_communication",
  "experience_level": "junior" | "mid" | "senior",
  "focus_areas": ["string"],
  "duration_minutes": number
}
```

### Send Response (Streaming)
```http
POST /api/interviews/{session_id}/respond
Content-Type: application/json

{
  "user_response": "string"
}
```

### Get Report
```http
GET /api/interviews/{session_id}/report
```

## 🚢 Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed deployment instructions for Vercel, Railway, and Render.

### Quick Deploy

**Frontend (Vercel)**
```bash
npm run build
vercel deploy
```

**Backend (Railway/Render)**
1. Push code to GitHub
2. Connect to Railway/Render
3. Set environment variables
4. Deploy!

## 📝 License

MIT License - see [LICENSE](LICENSE) file for details

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 🙏 Acknowledgments

- [OpenRouter](https://openrouter.ai/) for AI API access
- [Vercel](https://vercel.com/) for Next.js framework
- [FastAPI](https://fastapi.tiangolo.com/) for backend framework
- [Potpie](https://potpie.ai/) for the assessment opportunity

---

**Built with ❤️ for software engineers preparing for technical interviews**

*This project was created as part of the Potpie assessment*
