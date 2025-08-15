# 30 Days of AI Voice Agents

## Table of Contents
- [About the Project](#about-the-project)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Architecture Flow](#architecture-flow)
- [Technology Stack](#technology-stack)
- [Project Timeline](#project-timeline)
- [Installation and Setup](#installation-and-setup)
- [Usage](#usage)
- [Contributing](#contributing)
- [Acknowledgments](#acknowledgments)

## About the Project

This project documents the 14-day journey of building a fully functional, conversational AI voice agent. Starting from a simple server setup, the project evolved into a sophisticated, voice-first agent capable of understanding speech, maintaining conversation context, generating intelligent responses with an LLM, and speaking back to the user using synthesized voice.

### Key Features
- **Voice Interaction**: Real-time speech-to-text and text-to-speech capabilities
- **Conversational AI**: Powered by Google Gemini for intelligent responses
- **Interactive Interface**: Modern web-based UI with visual feedback
- **Modular Architecture**: Clean separation of concerns with FastAPI backend


## System Architecture

The application uses a modern client-server architecture. The backend orchestrates a pipeline of powerful AI services to create a seamless conversational experience.

### Components

####  User
- Interacts with the application through their browser
- Uses microphone to speak and listens to synthesized audio responses

####  Frontend (Browser)
- Lightweight frontend built with HTML, TailwindCSS, and vanilla JavaScript
- Captures audio, manages UI states (recording, thinking), and plays responses

####  Backend (FastAPI)
- Robust Python server using FastAPI framework
- Handles API requests, manages conversation history, and orchestrates the AI pipeline

####  AI Services
- **AssemblyAI (STT)**: Speech-to-Text conversion
- **Google Gemini (LLM)**: Large Language Model for intelligent responses
- **Murf AI (TTS)**: Text-to-Speech synthesis

### Architecture Flow
1. User speaks into the browser
2. Audio is sent to the backend → Backend transcribes (STT)
3. Backend processes with LLM (using chat history) → Generates speech (TTS)
4. Synthesized audio is returned and played in the browser

## Technology Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Backend Language** | Python | Core server-side development |
| **Web Framework** | FastAPI | High-performance web framework |
| **Frontend Language** | JavaScript | Client-side interactions |
| **CSS Framework** | TailwindCSS | Modern, utility-first styling |
| **Speech-to-Text** | AssemblyAI | Audio transcription |
| **Large Language Model** | Google Gemini | AI-powered responses |
| **Text-to-Speech** | Murf AI | Voice synthesis |

## Project Timeline

The project was developed over 14 days with the following key milestones:

| Day | Milestone | Category | Technologies |
|-----|-----------|----------|-------------|
| 1 | Project Setup | Backend | FastAPI, Uvicorn, HTML |
| 2 | First REST TTS Call | AI Integration | Murf AI, REST API |
| 3 | Playing Back TTS Audio | Frontend | JavaScript, HTML Audio |
| 4 | Build an Echo Bot | Frontend | MediaRecorder API |
| 5 | Send Audio to Server | Backend | FastAPI UploadFile |
| 6 | Server-Side Transcription | AI Integration | AssemblyAI SDK |
| 7 | Echo Bot v2 | AI Integration | STT + TTS Pipeline |
| 8 | Integrating an LLM | AI Integration | Google Gemini SDK |
| 9 | Full Non-Streaming Pipeline | Backend | Complete AI Pipeline |
| 10 | Chat History | Backend | Session Management |
| 11 | Error Handling | Backend | Exception Handling |
| 12 | Revamping the UI | Frontend | CSS Animations, State Management |
| 13 | Documentation | Project Management | Markdown, README |
| 14 | Code Refactoring & GitHub | Backend | Modular Architecture |

## Installation and Setup

### Prerequisites
- Python 3.8 or higher
- Modern web browser (Chrome recommended)
- API keys for AssemblyAI, Google Gemini, and Murf AI

### Setup Instructions

1. **Clone the Repository**
```bash
git clone https://github.com/your-username/ai-voice-agents.git
cd ai-voice-agents
```

2. **Install Dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure Environment Variables**
Create a `.env` file in the project root:
```env
ASSEMBLYAI_API_KEY=your_assemblyai_key
GOOGLE_GEMINI_API_KEY=your_gemini_key
MURF_AI_API_KEY=your_murf_key
```

4. **Run the Application**
```bash
uvicorn main:app --reload
```

5. **Access the Interface**
Open your browser and navigate to `http://localhost:8000`

## Usage

1. **Start Recording**: Click the microphone button to begin recording your voice
2. **Speak**: Talk naturally into your microphone
3. **Processing**: The system will transcribe your speech → generate a response → synthesize audio
4. **Listen**: The AI agent will respond with synthesized speech
5. **Continue**: The conversation maintains context for follow-up questions

### Features
- ✓ Real-time voice interaction
- ✓ Context-aware conversations
- ✓ Visual feedback during processing
- ✓ Error handling with fallback responses

## Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Focus Areas
- Adding streaming support for real-time responses
- Enhancing UI/UX design
- Integrating alternative AI services
- Performance optimizations
- Mobile responsiveness

## Acknowledgments

- **AssemblyAI** - For providing excellent speech-to-text capabilities
- **Google Gemini** - For powering the conversational AI
- **Murf AI** - For high-quality text-to-speech synthesis
- **FastAPI** - For the robust web framework
- **TailwindCSS** - For the modern styling framework

---

**Built with ❤️ for the AI community**

*Last Updated: August 15, 2025*