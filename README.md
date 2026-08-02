# RecoveryAI

> **Built during Prompt Wars Kerala 2026** 🏆  
> A multi-modal, GenAI-powered recovery and prevention platform supporting individuals navigating Substance Use Disorders (SUD) and their caregivers through personalized, voice-first, low-cognitive-load, and context-aware interventions.

---

## 🏆 Event Disclaimer

This project was conceptualized, designed, and implemented during the **Prompt Wars Kerala 2026** hackathon/event. It brings together generative AI, Retrieval-Augmented Generation (RAG), and human-centered design to provide immediate support during high-stress recovery moments when cognitive load is highest.

---

## 📌 Project Overview

RecoveryAI is an intelligent digital companion engineered to support individuals throughout their recovery journey while empowering family caregivers with actionable insights and guidance.

Unlike traditional chatbots, RecoveryAI is built around **zero-typing and low-cognitive-load interactions**, ensuring users can access vital emergency scripts, grounding protocols, and crisis assistance in moments of stress or craving with minimal effort.

---

## ✨ Key Features

- **Zero-Typing Emergency Assistance**: Prominent 1-tap Panic Button generating personalized 3-step emergency intervention scripts, direct 24/7 hotline numbers (988, 911), and immediate caregiver dispatch alerts.
- **Empathetic AI Companion ("Hope")**: LangGraph & LangChain stateful conversation agent tailored for recovery, continuously monitoring crisis markers and providing grounded support.
- **Daily Check-In & Mood Tracker**: Visual 1–10 mood and craving scales, trigger badges, and instant AI recovery feedback.
- **Evidence-Based RAG Education**: Pinecone vector-search Q&A system for medical, recovery, and harm-reduction literature.
- **Caregiver & Family Support Portal**: Account linking via 6-character code, live emergency alert feeds from loved ones, and AI-powered caregiver guidance.
- **Personalized Safety Planning**: Interactive safety plan builder covering warning signs, internal coping strategies, and AI-recommended enhancements.
- **Voice-First Interaction**: Integrated speech-to-text (OpenAI Whisper) and text-to-speech (OpenAI TTS) capabilities.

---

## 🛠️ Technology Stack

### Backend (`/BE`)
- **Framework**: FastAPI (Python 3.10+)
- **AI Orchestration**: LangGraph, LangChain, OpenAI (GPT-4o / GPT-4o-mini)
- **Database**: MongoDB (via Motor async driver)
- **Vector Store**: Pinecone (OpenAI `text-embedding-3-small` embeddings)
- **Authentication**: JWT Bearer Tokens with `bcrypt` password hashing
- **Voice Models**: OpenAI Whisper (STT) & OpenAI TTS

### Frontend (`/FE`)
- **Framework**: Next.js (App Router, React, TypeScript)
- **Styling**: Tailwind CSS with custom Glassmorphism theme
- **UI Components**: Lucide Icons, Custom Design Tokens

---

## 📂 Repository Structure

```
Consolidated/
├── BE/                       # FastAPI Backend Service
│   ├── app/
│   │   ├── ai/               # LangGraph graphs, RAG pipeline, OpenAI provider, prompts
│   │   ├── api/v1/           # API v1 router aggregation
│   │   ├── core/             # Middleware (Auth JWT, Rate Limiter, Logger), Config
│   │   ├── db/               # Motor MongoDB async client
│   │   ├── models/           # User, SafetyPlan, MoodLog, CrisisEvent schemas
│   │   └── modules/          # Domain modules (auth, companion, crisis, interventions, education, caregiver, safety, voice)
│   ├── tests/                # Pytest unit test suite
│   ├── main.py               # FastAPI app factory & CORS configuration
│   ├── run.py                # Server entry point
│   ├── requirements.txt      # Backend Python dependencies
│   └── .env.example          # Environment template
│
├── FE/                       # Next.js Frontend Web Application
│   ├── src/
│   │   ├── app/              # Page router (page.tsx, globals.css, layout.tsx)
│   │   └── lib/              # API client (api.ts) with JWT storage & sanitization
│   ├── public/
│   ├── package.json          # Frontend Node.js dependencies
│   └── .env.example          # Frontend environment template
│
├── .gitignore                # Root Git ignore file
└── README.md                 # Project documentation (You are here)
```

---

## 🚀 Quickstart Guide

### 1. Backend Setup (`/BE`)

```bash
# 1. Navigate to Backend directory
cd BE

# 2. Create & activate Python virtual environment
python -m venv venv

# Windows PowerShell:
.\venv\Scripts\activate
# macOS / Linux:
# source venv/bin/activate

# 3. Install backend dependencies
pip install -r requirements.txt

# 4. Configure environment variables
# Copy .env.example to .env and update your keys:
# OPENAI_API_KEY, PINECONE_API_KEY, MONGODB_URI

# 5. Run the backend server
python run.py
```
- Server will run on: `http://localhost:8000`
- Interactive Swagger API docs: `http://localhost:8000/docs`

---

### 2. Frontend Setup (`/FE`)

```bash
# 1. Open a new terminal and navigate to Frontend directory
cd FE

# 2. Install dependencies
npm install

# 3. Start Next.js development server
npm run dev
```
- Web Application will run on: `http://localhost:3000`

---

## 📄 License & Attribution

Developed during **Prompt Wars Kerala 2026**. All rights reserved.
