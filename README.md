# 🎯 LetsTrain.ai — Multimodal AI Interview Training System

> An intelligent, multimodal interview training platform that acts as a **coaching system**, not just an evaluator. Built with FastAPI, React, RAG, and real-time behavioral analysis.

---

## 🧠 What It Does

LetsTrain.ai simulates a real technical interview and evaluates candidates across **three strictly independent dimensions**:

| Dimension | Weight | How It's Measured |
|---|---|---|
| ✅ **Correctness** | 50% | Hybrid: LLM (60%) + Semantic Similarity (25%) + Keyword Coverage (15%) |
| 💬 **Clarity** | 30% | Rule-based: length, repetition, filler words, sentence structure |
| 🎥 **Confidence** | 20% | Multimodal: video cues (60%) + audio cues (25%) + text hesitation (15%) |

**Final Score = 0.50 × Correctness + 0.30 × Clarity + 0.20 × Confidence**

> A nervous but knowledgeable candidate will **never** be penalized on correctness. Confidence is fully decoupled.

---

## ✨ Key Features

- 📄 **Resume-Driven Question Generation** — Upload your resume + job description. The system uses RAG (FAISS + SBERT) to generate personalized questions tailored to your exact background.
- 🤖 **Hybrid Correctness Scoring** — Groq LLaMA 3.3 70B evaluates answers, cross-validated with SBERT cosine similarity and keyword coverage to prevent hallucination.
- 🎤 **Speech-to-Text** — Browser-based Web Speech API captures spoken answers in real time.
- 📹 **Video Behavioral Analysis** — MediaPipe FaceMesh tracks eye contact, blink rate, head stability, and facial stress indicators.
- 🔊 **Audio Behavioral Analysis** — librosa extracts speech rate, pause duration, pitch variation, and energy variation.
- ⚡ **Real-Time Nudging** — Live coaching prompts when confidence drops (e.g., "Maintain eye contact", "Take a slow breath").
- 📊 **Performance Dashboard** — Session history, score trends, radar skill charts, and improvement recommendations.
- 🔒 **JWT Authentication** — Secure user registration and login.

---

## 🏗️ Architecture

```
Frontend (React + Vite)
│
├── Webcam Capture (MediaPipe FaceMesh)
├── Microphone Capture (Web Speech API)
└── Interview UI + Dashboard
│
▼
Backend (FastAPI)
│
├── RAG Pipeline (FAISS + SBERT + Groq)
├── Correctness Evaluator (Groq + SBERT + Keywords)
├── Clarity Analyzer (Rule-based NLP)
├── Behavioral Confidence (Video + Audio + Text Fusion)
├── Feedback Generator (Gemini 1.5 Flash)
└── SQLite Database (SQLAlchemy)
```

---

## 🛠️ Tech Stack

**Frontend**
- React 18, Vite, TailwindCSS
- MediaPipe FaceMesh, Web Speech API
- Chart.js, Axios, Lucide Icons

**Backend**
- FastAPI, Python, SQLAlchemy, SQLite
- JWT Authentication (PyJWT, bcrypt)

**AI / ML**
- Groq API (LLaMA 3.3 70B) — question generation & correctness scoring
- Google Gemini 1.5 Flash — rich feedback & improvement tips
- SentenceTransformers (all-MiniLM-L6-v2) — semantic embeddings
- FAISS — vector similarity search
- librosa — audio feature extraction

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- Groq API Key ([get one free](https://console.groq.com))
- Google Gemini API Key ([get one free](https://aistudio.google.com))

### Backend Setup

```bash
cd backend
# Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\activate       # Windows
source .venv/bin/activate      # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your GROQ_API_KEY and GEMINI_API_KEY

# Start the server
python -m uvicorn main:app --reload
# OR on Windows, just run:
start.bat
```

Backend runs at: `http://localhost:8000`

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at: `http://localhost:5173`

---

## 🔑 Environment Variables

Create `backend/.env` from the provided `.env.example`:

```env
GROQ_API_KEY=your_groq_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here
SECRET_KEY=your_jwt_secret_key_here
```

---

## 📁 Project Structure

```
LetsTrain.ai/
├── backend/
│   ├── ai_modules/          # Core AI evaluation engines
│   │   ├── correctness.py   # Hybrid LLM + SBERT + keyword scoring
│   │   ├── clarity.py       # Rule-based clarity analysis
│   │   ├── behavioral_confidence.py  # Multimodal confidence fusion
│   │   ├── rag.py           # FAISS retrieval + question generation
│   │   ├── audio_analyzer.py
│   │   ├── video_analyzer.py
│   │   ├── feedback_generator.py
│   │   └── hierarchical.py  # Final score computation (50/30/20)
│   ├── routes/              # FastAPI route handlers
│   ├── models/              # SQLAlchemy database models
│   ├── services/            # AI service wrappers (Groq, Gemini)
│   ├── auth/                # JWT authentication
│   ├── main.py              # Application entry point
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/      # React UI components
│   │   └── hooks/           # Custom React hooks
│   └── package.json
└── README.md
```

---

## 📜 License

This project is developed as a Final Year Project (FYP). All rights reserved.

---

<div align="center">
  <b>Built with ❤️ as a Final Year Project</b>
</div>
