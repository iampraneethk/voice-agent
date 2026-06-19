# AI Voice Agent

An interactive AI-powered voice assistant built with **FastAPI**, **OpenAI Whisper**, **GPT-4o**, **OpenAI Text-to-Speech**, **LangChain**, and **DuckDuckGo Search**.

The project includes a modern browser-based UI with an animated professional AI avatar, microphone recording, spoken responses, chat history, text input, and voice playback.

## Features

- 🎙️ Browser microphone voice input
- 🧠 GPT-4o powered AI responses
- 🗣️ OpenAI Text-to-Speech audio output
- 📝 OpenAI Whisper speech-to-text transcription
- 🔎 DuckDuckGo web search through LangChain tools
- ⚡ FastAPI backend
- 🌐 Interactive browser UI
- 💬 Conversation history panel
- 🧍 Animated AI avatar interface
- ⏹️ Stop conversation control
- 🔊 Automatic response playback
- 📡 WebSocket endpoint included for future real-time streaming

## Tech Stack

- Python 3.11
- FastAPI
- Uvicorn
- OpenAI API
- OpenAI Whisper
- OpenAI Text-to-Speech
- LangChain
- DuckDuckGo Search
- HTML
- CSS
- JavaScript
- Browser MediaRecorder API

## Project Structure

```text
voice-agent/
├── backend_app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── static/
│   └── avatar.png
├── README.md
└── test_voice_agent.py
```

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/iampraneethk/voice-agent.git
cd voice-agent
```

### 2. Create a Python environment

Using Conda:

```bash
conda create -n vagent python=3.11 -y
conda activate vagent
```

Or using venv:

```bash
python3.11 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

### 4. Create environment file

```bash
cp .env.example .env
```

Update `.env` with your OpenAI API key:

```env
OPENAI_API_KEY=your_openai_api_key_here
ENV=production
PORT=8000
HOST=0.0.0.0
LOG_LEVEL=INFO
```

## Run Locally

```bash
python -m uvicorn backend_app:app --reload --port 8000
```

Open:

```text
http://127.0.0.1:8000
```

API docs:

```text
http://127.0.0.1:8000/docs
```

Health check:

```text
http://127.0.0.1:8000/health
```

## How It Works

```text
User speaks into browser microphone
        ↓
Audio is sent to FastAPI backend
        ↓
OpenAI Whisper converts speech to text
        ↓
LangChain agent processes the request
        ↓
GPT-4o generates the response
        ↓
OpenAI TTS converts response to speech
        ↓
Browser plays the audio response
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Interactive voice agent UI |
| GET | `/health` | Health check |
| POST | `/voice/process` | Voice input → AI response → audio output |
| POST | `/voice/text-only` | Text input → AI text response |
| POST | `/voice/speak` | Text → speech audio |
| POST | `/voice/process-audio` | Voice input → direct audio response |
| WebSocket | `/ws/voice` | Experimental real-time voice endpoint |

## Example Usage

### Text-only request

```bash
curl -X POST "http://127.0.0.1:8000/voice/text-only?text=Explain%20FastAPI%20in%20simple%20terms"
```

### Voice upload request

```bash
curl -X POST "http://127.0.0.1:8000/voice/process" \
  -F "file=@sample_audio.webm"
```

## Environment Variables

| Variable | Description |
|---|---|
| `OPENAI_API_KEY` | Your OpenAI API key |
| `ENV` | Application environment |
| `PORT` | Server port |
| `HOST` | Server host |
| `LOG_LEVEL` | Logging level |

## Security Notes

Never commit your `.env` file.

The `.gitignore` file should include:

```gitignore
.env
__pycache__/
*.pyc
.DS_Store
venv/
.venv/
```

If an API key is accidentally committed, revoke it immediately and create a new one.

## Future Improvements

- Real-time streaming voice conversation
- Three.js or WebGL 3D avatar
- Ready Player Me avatar integration
- Live lip-sync animation
- D-ID / HeyGen / Tavus talking-head API support
- Persistent conversation history
- User authentication
- Deployment to Render, Railway, or AWS

## Author

**Praneeth Koppolu**

GitHub: [iampraneethk](https://github.com/iampraneethk)
