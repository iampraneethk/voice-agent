"""
Voice Agent Backend - FastAPI
Fully Animated Interactive AI Voice Assistant UI
"""

from dotenv import load_dotenv
load_dotenv()

import os
import time
import base64
import asyncio
import logging
from io import BytesIO

import uvicorn
from fastapi import FastAPI, File, UploadFile, WebSocket, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from openai import OpenAI

from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_openai import ChatOpenAI
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder


# ================= LOGGING =================

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ================= CONFIG =================

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY is missing. Add it to your .env file.")


# ================= FASTAPI APP =================

app = FastAPI(title="Voice Agent API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")


# ================= OPENAI + LANGCHAIN =================

client = OpenAI(api_key=OPENAI_API_KEY)

llm = ChatOpenAI(
    model="gpt-4o",
    temperature=0.7,
    api_key=OPENAI_API_KEY,
)

tools = [DuckDuckGoSearchRun()]

prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
You are a professional AI voice assistant.
You speak clearly, briefly, and helpfully.
You are strong in software engineering, AI, cloud, backend systems, production support, and career guidance.
When the user asks technical questions, answer like a senior engineer with practical examples.
Keep voice responses natural and not too long unless the user asks for details.
"""
    ),
    ("human", "{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad"),
])

agent = create_openai_tools_agent(
    llm=llm,
    tools=tools,
    prompt=prompt,
)

agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=False,
    handle_parsing_errors=True,
)


# ================= UTILITIES =================

def get_safe_extension(filename: str | None) -> str:
    if not filename or "." not in filename:
        return "webm"

    extension = filename.split(".")[-1].lower()

    allowed = {
        "flac", "m4a", "mp3", "mp4", "mpeg",
        "mpga", "oga", "ogg", "wav", "webm"
    }

    return extension if extension in allowed else "webm"


async def speech_to_text(audio_bytes: bytes, filename: str = "recording.webm") -> str:
    start = time.time()

    extension = get_safe_extension(filename)
    temp_path = f"/tmp/voice_input.{extension}"

    with open(temp_path, "wb") as f:
        f.write(audio_bytes)

    try:
        with open(temp_path, "rb") as audio_file:
            transcript = await asyncio.to_thread(
                lambda: client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                )
            )

        logger.info(f"STT latency: {time.time() - start:.3f}s")
        return transcript.text

    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


async def text_to_speech(text: str) -> bytes:
    start = time.time()

    response = await asyncio.to_thread(
        lambda: client.audio.speech.create(
            model="tts-1",
            voice="alloy",
            input=text,
        )
    )

    logger.info(f"TTS latency: {time.time() - start:.3f}s")
    return response.content


async def process_with_agent(text: str) -> str:
    start = time.time()

    result = await asyncio.to_thread(
        lambda: agent_executor.invoke({
            "input": text,
        })
    )

    logger.info(f"Agent latency: {time.time() - start:.3f}s")
    return result["output"]


# ================= UI =================

@app.get("/")
async def home():
    return HTMLResponse("""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>AI Voice Agent</title>

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            min-height: 100vh;
            font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            background:
                radial-gradient(circle at top left, rgba(0, 153, 255, 0.25), transparent 35%),
                radial-gradient(circle at bottom right, rgba(80, 70, 255, 0.20), transparent 35%),
                linear-gradient(135deg, #020617, #07111f 45%, #020617);
            color: #f8fafc;
            overflow-x: hidden;
        }

        .app-shell {
            min-height: 100vh;
            display: grid;
            grid-template-columns: 260px 1fr 390px;
            gap: 24px;
            padding: 24px;
        }

        .panel {
            background: rgba(15, 23, 42, 0.72);
            border: 1px solid rgba(148, 163, 184, 0.18);
            box-shadow: 0 24px 70px rgba(0, 0, 0, 0.45);
            backdrop-filter: blur(22px);
            border-radius: 28px;
        }

        .sidebar {
            padding: 24px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }

        .brand {
            display: flex;
            align-items: center;
            gap: 14px;
            margin-bottom: 36px;
        }

        .logo {
            width: 52px;
            height: 52px;
            border-radius: 50%;
            display: grid;
            place-items: center;
            background: linear-gradient(135deg, #0284c7, #38bdf8);
            box-shadow: 0 0 35px rgba(56, 189, 248, 0.55);
            font-size: 24px;
        }

        .brand h1 {
            margin: 0;
            font-size: 20px;
        }

        .brand span {
            color: #38bdf8;
            font-size: 14px;
        }

        .nav-item {
            padding: 16px 18px;
            margin-bottom: 12px;
            border-radius: 16px;
            color: #cbd5e1;
            background: transparent;
            cursor: pointer;
            transition: 0.2s ease;
        }

        .nav-item:hover {
            background: rgba(59, 130, 246, 0.12);
            color: #e0f2fe;
        }

        .nav-item.active {
            background: rgba(59, 130, 246, 0.22);
            color: #7dd3fc;
        }

        .status-box {
            padding: 18px;
            border-radius: 18px;
            background: rgba(2, 6, 23, 0.55);
            border: 1px solid rgba(148, 163, 184, 0.14);
            font-size: 14px;
            color: #cbd5e1;
        }

        .online-dot {
            display: inline-block;
            width: 9px;
            height: 9px;
            background: #22c55e;
            border-radius: 50%;
            margin-right: 8px;
            box-shadow: 0 0 18px #22c55e;
        }

        .main {
            position: relative;
            overflow: hidden;
            min-height: calc(100vh - 48px);
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
        }

        .avatar-wrap {
            position: relative;
            width: min(620px, 90%);
            aspect-ratio: 1 / 1.05;
            border-radius: 36px;
            overflow: hidden;
            background:
                linear-gradient(180deg, rgba(15, 23, 42, 0.05), rgba(2, 6, 23, 0.92)),
                url('/static/avatar.png');
            background-size: cover;
            background-position: center;
            border: 1px solid rgba(125, 211, 252, 0.18);
            box-shadow:
                inset 0 -120px 120px rgba(2, 6, 23, 0.85),
                0 0 90px rgba(56, 189, 248, 0.18);
            transition: transform 0.25s ease;
            animation: avatarIdle 4s infinite ease-in-out;
        }

        @keyframes avatarIdle {
            0%, 100% {
                transform: translateY(0) scale(1);
                filter: brightness(1);
            }

            50% {
                transform: translateY(-6px) scale(1.01);
                filter: brightness(1.08);
            }
        }

        .avatar-wrap.listening {
            animation:
                avatarIdle 4s infinite ease-in-out,
                listeningGlow 1.4s infinite ease-in-out;
        }

        @keyframes listeningGlow {
            0%, 100% {
                box-shadow:
                    inset 0 -120px 120px rgba(2, 6, 23, 0.85),
                    0 0 70px rgba(56, 189, 248, 0.18);
            }

            50% {
                box-shadow:
                    inset 0 -120px 120px rgba(2, 6, 23, 0.85),
                    0 0 130px rgba(56, 189, 248, 0.65);
            }
        }

        .avatar-wrap.talking {
            animation:
                avatarTalk 0.55s infinite ease-in-out,
                speakingGlow 1s infinite ease-in-out;
        }

        @keyframes avatarTalk {
            0% {
                transform: translateY(0) rotate(0deg) scale(1);
            }

            25% {
                transform: translateY(-5px) rotate(-0.6deg) scale(1.012);
            }

            50% {
                transform: translateY(-9px) rotate(0.6deg) scale(1.02);
            }

            75% {
                transform: translateY(-4px) rotate(-0.4deg) scale(1.01);
            }

            100% {
                transform: translateY(0) rotate(0deg) scale(1);
            }
        }

        @keyframes speakingGlow {
            0%, 100% {
                box-shadow:
                    inset 0 -120px 120px rgba(2, 6, 23, 0.85),
                    0 0 80px rgba(34, 197, 94, 0.25);
            }

            50% {
                box-shadow:
                    inset 0 -120px 120px rgba(2, 6, 23, 0.85),
                    0 0 140px rgba(34, 197, 94, 0.65);
            }
        }

        .avatar-breath-glow {
            position: absolute;
            inset: 0;
            background:
                radial-gradient(circle at 50% 40%, rgba(56, 189, 248, 0.14), transparent 34%),
                radial-gradient(circle at 50% 68%, rgba(34, 197, 94, 0.10), transparent 38%);
            opacity: 0.7;
            animation: breathGlow 3s infinite ease-in-out;
            z-index: 2;
            pointer-events: none;
        }

        @keyframes breathGlow {
            0%, 100% {
                opacity: 0.35;
                transform: scale(1);
            }

            50% {
                opacity: 0.85;
                transform: scale(1.04);
            }
        }

        .avatar-eye {
            position: absolute;
            top: 38%;
            width: 26px;
            height: 8px;
            border-radius: 999px;
            background: rgba(56, 189, 248, 0.85);
            box-shadow: 0 0 18px rgba(56, 189, 248, 0.9);
            z-index: 20;
            opacity: 0.75;
            animation: blink 4.5s infinite ease-in-out;
            pointer-events: none;
        }

        .eye-left {
            left: 42%;
        }

        .eye-right {
            right: 42%;
        }

        @keyframes blink {
            0%, 92%, 100% {
                transform: scaleY(1);
                opacity: 0.75;
            }

            95% {
                transform: scaleY(0.12);
                opacity: 1;
            }
        }

        .avatar-mouth {
            position: absolute;
            left: 50%;
            top: 54%;
            transform: translateX(-50%);
            width: 46px;
            height: 10px;
            border-radius: 999px;
            background: rgba(15, 23, 42, 0.95);
            border: 2px solid rgba(56, 189, 248, 0.95);
            box-shadow:
                0 0 18px rgba(56, 189, 248, 0.95),
                inset 0 0 12px rgba(56, 189, 248, 0.4);
            opacity: 0;
            z-index: 25;
            pointer-events: none;
        }

        .avatar-wrap.talking .avatar-mouth {
            opacity: 1;
            animation: mouthMove 0.18s infinite ease-in-out;
        }

        @keyframes mouthMove {
            0% {
                height: 7px;
                width: 34px;
                border-radius: 999px;
            }

            25% {
                height: 20px;
                width: 48px;
                border-radius: 45%;
            }

            50% {
                height: 32px;
                width: 58px;
                border-radius: 50%;
            }

            75% {
                height: 18px;
                width: 44px;
                border-radius: 45%;
            }

            100% {
                height: 8px;
                width: 36px;
                border-radius: 999px;
            }
        }

        .avatar-face-layer {
            position: absolute;
            inset: 0;
            background: linear-gradient(
                180deg,
                transparent 0%,
                rgba(56, 189, 248, 0.12) 48%,
                transparent 100%
            );
            transform: translateY(-100%);
            animation: faceScan 5s infinite linear;
            opacity: 0.45;
            z-index: 3;
            pointer-events: none;
        }

        @keyframes faceScan {
            0% {
                transform: translateY(-100%);
            }

            100% {
                transform: translateY(100%);
            }
        }

        .center-caption {
            position: absolute;
            bottom: 110px;
            width: 100%;
            text-align: center;
            padding: 0 22px;
            z-index: 30;
        }

        .state-text {
            font-size: 36px;
            font-weight: 700;
            margin-bottom: 18px;
            text-shadow: 0 4px 30px rgba(0, 0, 0, 0.8);
        }

        .subtitle {
            color: #dbeafe;
            font-size: 18px;
        }

        .wave {
            display: flex;
            justify-content: center;
            align-items: center;
            gap: 5px;
            height: 44px;
            margin-bottom: 10px;
        }

        .wave span {
            display: block;
            width: 5px;
            height: 15px;
            border-radius: 999px;
            background: #38bdf8;
            box-shadow: 0 0 18px rgba(56, 189, 248, 0.9);
            animation: wave 1s infinite ease-in-out;
        }

        .wave span:nth-child(2) { animation-delay: 0.1s; }
        .wave span:nth-child(3) { animation-delay: 0.2s; }
        .wave span:nth-child(4) { animation-delay: 0.3s; }
        .wave span:nth-child(5) { animation-delay: 0.4s; }
        .wave span:nth-child(6) { animation-delay: 0.5s; }

        @keyframes wave {
            0%, 100% {
                height: 12px;
                opacity: 0.55;
            }
            50% {
                height: 42px;
                opacity: 1;
            }
        }

        .control-bar {
            width: min(760px, 92%);
            margin-top: -52px;
            z-index: 35;
            padding: 22px;
            border-radius: 34px;
            background: rgba(15, 23, 42, 0.82);
            border: 1px solid rgba(148, 163, 184, 0.2);
            box-shadow: 0 24px 70px rgba(0, 0, 0, 0.55);
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 18px;
            flex-wrap: wrap;
        }

        button {
            border: none;
            cursor: pointer;
            color: white;
            font-size: 15px;
            border-radius: 18px;
            padding: 14px 20px;
            background: rgba(30, 41, 59, 0.95);
            transition: 0.2s ease;
        }

        button:hover {
            transform: translateY(-1px);
            background: rgba(51, 65, 85, 1);
        }

        .mic-button {
            width: 94px;
            height: 94px;
            border-radius: 50%;
            font-size: 38px;
            display: grid;
            place-items: center;
            background: radial-gradient(circle, #38bdf8, #0f172a 70%);
            box-shadow: 0 0 42px rgba(56, 189, 248, 0.65);
        }

        .mic-button.recording {
            background: radial-gradient(circle, #ef4444, #7f1d1d 70%);
            box-shadow: 0 0 45px rgba(239, 68, 68, 0.75);
        }

        .conversation {
            padding: 22px;
            display: flex;
            flex-direction: column;
            min-height: calc(100vh - 48px);
        }

        .conversation h2 {
            margin: 8px 0 20px;
            font-size: 22px;
        }

        .chat-list {
            flex: 1;
            overflow-y: auto;
            padding-right: 4px;
            max-height: calc(100vh - 210px);
        }

        .message {
            padding: 16px;
            margin-bottom: 14px;
            border-radius: 18px;
            background: rgba(30, 41, 59, 0.75);
            border: 1px solid rgba(148, 163, 184, 0.12);
            line-height: 1.55;
            font-size: 14px;
        }

        .message .role {
            font-weight: 700;
            margin-bottom: 8px;
        }

        .user .role {
            color: #38bdf8;
        }

        .ai .role {
            color: #86efac;
        }

        .system .role {
            color: #fbbf24;
        }

        .text-input {
            display: flex;
            gap: 10px;
            margin-top: 14px;
        }

        .text-input input {
            flex: 1;
            background: rgba(2, 6, 23, 0.65);
            color: white;
            border: 1px solid rgba(148, 163, 184, 0.18);
            border-radius: 16px;
            padding: 14px;
            outline: none;
        }

        .text-input button {
            background: linear-gradient(135deg, #2563eb, #38bdf8);
        }

        .stop-conversation-btn {
            width: 100%;
            margin-top: 14px;
            background: linear-gradient(135deg, #991b1b, #ef4444);
            color: white;
            font-weight: 700;
            border-radius: 16px;
            padding: 14px;
        }

        .stop-conversation-btn:hover {
            background: linear-gradient(135deg, #7f1d1d, #dc2626);
        }

        audio {
            display: none;
        }

        @media (max-width: 1100px) {
            .app-shell {
                grid-template-columns: 1fr;
            }

            .sidebar {
                display: none;
            }

            .conversation {
                min-height: 500px;
            }

            .chat-list {
                max-height: 420px;
            }
        }
    </style>
</head>

<body>
    <div class="app-shell">

        <aside class="sidebar panel">
            <div>
                <div class="brand">
                    <div class="logo">🎙️</div>
                    <div>
                        <h1>Voice Agent</h1>
                        <span>AI Assistant</span>
                    </div>
                </div>

                <div class="nav-item active" onclick="switchPage('home', this)">🏠 Home</div>
                <div class="nav-item" onclick="switchPage('conversations', this)">💬 Conversations</div>
                <div class="nav-item" onclick="switchPage('settings', this)">⚙️ Settings</div>
                <div class="nav-item" onclick="switchPage('about', this)">ℹ️ About</div>
            </div>

            <div class="status-box">
                <p><span class="online-dot"></span>Online</p>
                <p><strong>Model</strong><br>GPT-4o</p>
                <p><strong>Voice</strong><br>Alloy</p>
                <p><strong>Mode</strong><br>Interactive Voice</p>
            </div>
        </aside>

        <main class="main panel">
            <div id="avatar" class="avatar-wrap">
                <div class="avatar-face-layer"></div>
                <div class="avatar-eye eye-left"></div>
                <div class="avatar-eye eye-right"></div>
                <div class="avatar-mouth"></div>
                <div class="avatar-breath-glow"></div>

                <div class="center-caption">
                    <div id="stateText" class="state-text">Ready</div>

                    <div class="wave" id="wave" style="display:none;">
                        <span></span><span></span><span></span>
                        <span></span><span></span><span></span>
                    </div>

                    <div id="subtitle" class="subtitle">
                        Click the microphone and start speaking.
                    </div>
                </div>
            </div>

            <div class="control-bar">
                <button onclick="startRecording()">Start Conversation</button>
                <button id="micBtn" class="mic-button" onclick="toggleRecording()">🎤</button>
                <button onclick="stopRecording()">Stop Recording</button>
            </div>

            <audio id="player" controls></audio>
        </main>

        <section class="conversation panel">
            <h2 id="panelTitle">Conversation</h2>

            <div id="dynamicPanel">
                <div id="chatList" class="chat-list">
                    <div class="message ai">
                        <div class="role">AI Assistant</div>
                        <div>Hello, I am ready. Ask me anything by voice or text.</div>
                    </div>
                </div>

                <div class="text-input">
                    <input id="textBox" placeholder="Type instead..." onkeydown="handleEnter(event)" />
                    <button onclick="sendText()">➤</button>
                </div>

                <button class="stop-conversation-btn" onclick="stopConversation()">
                    ⏹ Stop Conversation
                </button>
            </div>
        </section>
    </div>

<script>
    let mediaRecorder;
    let audioChunks = [];
    let isRecording = false;
    let currentAudioUrl = null;

    const stateText = document.getElementById("stateText");
    const subtitle = document.getElementById("subtitle");
    const wave = document.getElementById("wave");
    const avatar = document.getElementById("avatar");
    const micBtn = document.getElementById("micBtn");
    const player = document.getElementById("player");

    function getChatList() {
        return document.getElementById("chatList");
    }

    function setState(state, sub, active=false, talking=false) {
        stateText.innerText = state;
        subtitle.innerText = sub;

        wave.style.display = active ? "flex" : "none";

        avatar.classList.toggle("listening", active);
        avatar.classList.toggle("talking", talking);

        micBtn.classList.toggle("recording", active);
    }

    function escapeHtml(text) {
        const div = document.createElement("div");
        div.innerText = text;
        return div.innerHTML;
    }

    function addMessage(role, text) {
        const chatList = getChatList();

        if (!chatList) {
            return;
        }

        const msg = document.createElement("div");

        let className = "ai";
        if (role === "You") {
            className = "user";
        }
        if (role === "System") {
            className = "system";
        }

        msg.className = "message " + className;

        msg.innerHTML = `
            <div class="role">${role}</div>
            <div>${escapeHtml(text)}</div>
        `;

        chatList.appendChild(msg);
        chatList.scrollTop = chatList.scrollHeight;
    }

    function conversationTemplate() {
        return `
            <div id="chatList" class="chat-list">
                <div class="message ai">
                    <div class="role">AI Assistant</div>
                    <div>Hello, I am ready. Ask me anything by voice or text.</div>
                </div>
            </div>

            <div class="text-input">
                <input id="textBox" placeholder="Type instead..." onkeydown="handleEnter(event)" />
                <button onclick="sendText()">➤</button>
            </div>

            <button class="stop-conversation-btn" onclick="stopConversation()">
                ⏹ Stop Conversation
            </button>
        `;
    }

    function switchPage(page, element) {
        document.querySelectorAll(".nav-item").forEach(item => {
            item.classList.remove("active");
        });

        element.classList.add("active");

        const panelTitle = document.getElementById("panelTitle");
        const dynamicPanel = document.getElementById("dynamicPanel");

        if (page === "home" || page === "conversations") {
            panelTitle.innerText = "Conversation";
            dynamicPanel.innerHTML = conversationTemplate();
        }

        if (page === "settings") {
            panelTitle.innerText = "Settings";

            dynamicPanel.innerHTML = `
                <div class="message ai">
                    <div class="role">Voice Settings</div>
                    <div>
                        <p><strong>Voice:</strong> Alloy</p>
                        <p><strong>Model:</strong> GPT-4o</p>
                        <p><strong>Input:</strong> Browser microphone</p>
                        <p><strong>Response:</strong> Spoken audio + chat text</p>
                    </div>
                </div>

                <div class="message ai">
                    <div class="role">How To Use</div>
                    <div>
                        Click the microphone button, speak your question, then click Stop Recording.
                        The assistant will answer through voice and text.
                    </div>
                </div>

                <div class="message ai">
                    <div class="role">Tip</div>
                    <div>
                        If microphone access fails, allow microphone permission in your browser settings.
                    </div>
                </div>
            `;
        }

        if (page === "about") {
            panelTitle.innerText = "About";

            dynamicPanel.innerHTML = `
                <div class="message ai">
                    <div class="role">About This Project</div>
                    <div>
                        This is an AI-powered Voice Agent built with FastAPI, OpenAI Whisper,
                        GPT-4o, OpenAI Text-to-Speech, LangChain, and DuckDuckGo Search.
                    </div>
                </div>

                <div class="message ai">
                    <div class="role">Tech Stack</div>
                    <div>
                        Python 3.11, FastAPI, OpenAI API, LangChain, Uvicorn,
                        HTML, CSS, JavaScript, and browser microphone APIs.
                    </div>
                </div>

                <div class="message ai">
                    <div class="role">Purpose</div>
                    <div>
                        This project demonstrates a realistic AI voice assistant that can listen,
                        think, search, respond, and speak back to the user.
                    </div>
                </div>
            `;
        }
    }

    async function startRecording() {
        if (isRecording) return;

        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });

            mediaRecorder = new MediaRecorder(stream, {
                mimeType: "audio/webm"
            });

            audioChunks = [];

            mediaRecorder.ondataavailable = event => {
                if (event.data.size > 0) {
                    audioChunks.push(event.data);
                }
            };

            mediaRecorder.onstop = async () => {
                stream.getTracks().forEach(track => track.stop());

                if (audioChunks.length > 0) {
                    await sendAudio();
                }
            };

            mediaRecorder.start();
            isRecording = true;

            setState(
                "Listening...",
                "Speak naturally. Click Stop Recording when finished.",
                true,
                false
            );

        } catch (error) {
            console.error(error);
            setState(
                "Microphone blocked",
                "Please allow microphone access in your browser.",
                false,
                false
            );
        }
    }

    function stopRecording() {
        if (!isRecording || !mediaRecorder) return;

        isRecording = false;
        mediaRecorder.stop();

        setState(
            "Processing...",
            "Converting your voice and thinking...",
            false,
            false
        );
    }

    function toggleRecording() {
        if (isRecording) {
            stopRecording();
        } else {
            startRecording();
        }
    }

    function stopConversation() {
        if (isRecording && mediaRecorder) {
            isRecording = false;

            try {
                mediaRecorder.stop();
            } catch (e) {
                console.log("Recorder already stopped");
            }
        }

        if (player) {
            player.pause();
            player.currentTime = 0;
            player.src = "";
        }

        if (currentAudioUrl) {
            URL.revokeObjectURL(currentAudioUrl);
            currentAudioUrl = null;
        }

        audioChunks = [];

        setState(
            "Stopped",
            "Conversation stopped. Click microphone to start again.",
            false,
            false
        );

        addMessage("System", "Conversation stopped.");
    }

    async function sendAudio() {
        try {
            const audioBlob = new Blob(audioChunks, { type: "audio/webm" });

            const formData = new FormData();
            formData.append("file", audioBlob, "recording.webm");

            const response = await fetch("/voice/process", {
                method: "POST",
                body: formData
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "Request failed");
            }

            addMessage("You", data.user_input);
            addMessage("AI Assistant", data.agent_response);

            setState(
                "Speaking...",
                "Playing the assistant response.",
                true,
                true
            );

            player.src = "data:audio/mpeg;base64," + data.audio_base64;
            await player.play();

            player.onended = () => {
                setState(
                    "Ready",
                    "Click the microphone to continue.",
                    false,
                    false
                );
            };

        } catch (error) {
            console.error(error);
            addMessage("AI Assistant", "Error: " + error.message);

            setState(
                "Error",
                "Something went wrong. Try again.",
                false,
                false
            );
        }
    }

    async function sendText() {
        const textBox = document.getElementById("textBox");

        if (!textBox) return;

        const text = textBox.value.trim();

        if (!text) return;

        textBox.value = "";
        addMessage("You", text);

        setState(
            "Thinking...",
            "Processing your text request.",
            true,
            false
        );

        try {
            const response = await fetch(
                "/voice/text-only?text=" + encodeURIComponent(text),
                {
                    method: "POST"
                }
            );

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "Request failed");
            }

            addMessage("AI Assistant", data.response);

            setState(
                "Speaking...",
                "Generating and playing voice response.",
                true,
                true
            );

            const ttsResponse = await fetch(
                "/voice/speak?text=" + encodeURIComponent(data.response),
                {
                    method: "POST"
                }
            );

            if (!ttsResponse.ok) {
                throw new Error("Failed to generate speech");
            }

            const audioBlob = await ttsResponse.blob();

            if (currentAudioUrl) {
                URL.revokeObjectURL(currentAudioUrl);
            }

            currentAudioUrl = URL.createObjectURL(audioBlob);

            player.src = currentAudioUrl;
            await player.play();

            player.onended = () => {
                setState(
                    "Ready",
                    "Ask another question.",
                    false,
                    false
                );
            };

        } catch (error) {
            console.error(error);
            addMessage("AI Assistant", "Error: " + error.message);

            setState(
                "Error",
                "Something went wrong. Try again.",
                false,
                false
            );
        }
    }

    function handleEnter(event) {
        if (event.key === "Enter") {
            sendText();
        }
    }
</script>

</body>
</html>
""")


# ================= ENDPOINTS =================

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "voice-agent",
        "model": "gpt-4o",
    }


@app.post("/voice/process")
async def process_voice(file: UploadFile = File(...)):
    start_time = time.time()

    try:
        audio_bytes = await file.read()

        logger.info(f"Filename: {file.filename}")
        logger.info(f"Content-Type: {file.content_type}")
        logger.info(f"Size: {len(audio_bytes)} bytes")

        logger.info("Starting STT...")
        user_text = await speech_to_text(audio_bytes, file.filename)

        logger.info(f"User said: {user_text}")

        logger.info("Running agent...")
        agent_response = await process_with_agent(user_text)

        logger.info(f"Agent response: {agent_response}")

        logger.info("Starting TTS...")
        response_audio = await text_to_speech(agent_response)

        total_latency = (time.time() - start_time) * 1000

        return {
            "status": "success",
            "user_input": user_text,
            "agent_response": agent_response,
            "audio_base64": base64.b64encode(response_audio).decode(),
            "latency_ms": total_latency,
        }

    except Exception as e:
        logger.error(f"Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/voice/text-only")
async def process_text_only(text: str):
    start_time = time.time()

    try:
        agent_response = await process_with_agent(text)
        latency = (time.time() - start_time) * 1000

        return {
            "status": "success",
            "input": text,
            "response": agent_response,
            "latency_ms": latency,
        }

    except Exception as e:
        logger.error(f"Text-only error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/voice/speak")
async def speak_text(text: str):
    try:
        audio = await text_to_speech(text)

        return StreamingResponse(
            BytesIO(audio),
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": "inline; filename=response.mp3"
            }
        )

    except Exception as e:
        logger.error(f"TTS error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/voice/process-audio")
async def process_voice_audio(file: UploadFile = File(...)):
    try:
        audio_bytes = await file.read()
        user_text = await speech_to_text(audio_bytes, file.filename)
        agent_response = await process_with_agent(user_text)
        response_audio = await text_to_speech(agent_response)

        return StreamingResponse(
            BytesIO(response_audio),
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": "inline; filename=response.mp3"
            }
        )

    except Exception as e:
        logger.error(f"Audio response error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.websocket("/ws/voice")
async def websocket_voice(websocket: WebSocket):
    await websocket.accept()

    try:
        while True:
            data = await websocket.receive_bytes()

            start = time.time()

            text = await speech_to_text(data, "recording.webm")
            response = await process_with_agent(text)
            audio = await text_to_speech(response)

            latency = (time.time() - start) * 1000

            await websocket.send_json({
                "text": text,
                "response": response,
                "latency_ms": latency,
                "audio_base64": base64.b64encode(audio).decode(),
            })

    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
        await websocket.close()


# ================= MAIN =================

if __name__ == "__main__":
    uvicorn.run(
        "backend_app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )