<div align="center">

# A.N.A.S V1 — Autonomous Neural Assistant System

**J.A.R.V.I.S-like desktop AI assistant built on OpenClaw**

A modern desktop interface built on top of **OpenClaw**, combining **Azure AI Foundry**, **Azure Speech Services**, and a custom **Electron UI** to create a powerful voice-enabled AI assistant.

<br />

[![Electron](https://img.shields.io/badge/Electron-31-47848F?logo=electron)](https://www.electronjs.org/)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react)](https://reactjs.org/)
[![Azure AI Foundry](https://img.shields.io/badge/Azure%20AI%20Foundry-0089D6?logo=microsoftazure)](https://azure.microsoft.com/products/ai-foundry)
[![Azure Speech](https://img.shields.io/badge/Azure%20Speech-0089D6?logo=microsoftazure)](https://azure.microsoft.com/products/azure-ai-speech)
[![Python](https://img.shields.io/badge/Python-3776AB?logo=python)](https://www.python.org/)
[![OpenClaw](https://img.shields.io/badge/OpenClaw-000000)](https://github.com/BabaYaga0010)
[![MIT License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

---

# A.N.A.S V1 — Autonomous Neural Assistant System

> A.N.A.S is a modern desktop interface built on top of **OpenClaw**, combining **Azure AI Foundry**, **Azure Speech Services**, and a custom **Electron UI** to create a powerful voice-enabled AI assistant.

---

## 🚀 Overview

A.N.A.S transforms OpenClaw into a complete desktop experience. Instead of interacting with OpenClaw through the terminal, A.N.A.S provides:

- 🖥️ Modern desktop interface
- 🎤 Voice interaction
- 🔊 Azure Neural Text-to-Speech
- 🧠 Azure AI Foundry model integration
- 💬 Conversation history
- 📡 Real-time agent monitoring
- 📁 Project management workspace

> The goal is to provide a **J.A.R.V.I.S-like experience** while leveraging the power of OpenClaw's agent architecture.

---

## ✨ Features

### 🎤 Voice Assistant

- Speech-to-text input
- Natural conversation
- Continuous interaction
- Voice commands

### 🔊 Azure Neural TTS

High-quality AI-generated voices using Azure Speech Services.

- Multiple voices
- Low latency
- Natural pronunciation
- Real-time audio playback

### 🧠 Azure AI Foundry Integration

Use Azure-hosted AI models as the reasoning engine. Supported models include:

- GPT-4o
- GPT-4.1
- DeepSeek models
- Llama models
- Custom Azure AI Foundry deployments

### 🖥️ Modern Desktop UI

Built with **Electron** and **React**.

- Chat interface
- Voice controls
- Agent monitoring
- Settings management
- Conversation history

### ⚡ OpenClaw Integration

A.N.A.S uses OpenClaw as its agent execution layer.

- Tool execution
- Agent orchestration
- Memory management
- Task execution
- Workflow automation

---

## 🏗️ Architecture

```
User
 │
 ▼
Electron + React UI
 │
 ▼
A.N.A.S Backend
 │
 ├── Azure Speech Service
 │      ├── Speech To Text
 │      └── Text To Speech
 │
 ├── Azure AI Foundry
 │      └── AI Reasoning Models
 │
 └── OpenClaw
        ├── Agent Runtime
        ├── Tools
        ├── Memory
        └── Task Execution
```

---

## 📂 Project Structure

```
A.N.A.S/
│
├── electron/
│   ├── main.js
│   └── preload.js
│
├── src/
│   ├── components/
│   ├── pages/
│   ├── hooks/
│   └── services/
│
├── backend/
│   ├── openclaw_bridge.py
│   ├── azure_foundry.py
│   ├── azure_tts.py
│   ├── websocket_server.py
│   └── config.py
│
├── memory/
│
├── assets/
│
├── package.json
├── requirements.txt
├── .env
└── README.md
```

---

## 🛠️ Technology Stack

| Component            | Technology            |
|----------------------|-----------------------|
| Desktop Application  | Electron              |
| Frontend             | React                 |
| Styling              | TailwindCSS           |
| Backend              | Python                |
| Agent Framework      | OpenClaw              |
| AI Models            | Azure AI Foundry      |
| Text To Speech       | Azure Speech Services |
| Communication        | WebSockets            |
| Storage              | Local Files / SQLite  |

---

## ⚙️ Configuration

Create a `.env` file in the root directory:

```env
AZURE_AI_FOUNDRY_ENDPOINT=
AZURE_AI_FOUNDRY_KEY=
AZURE_SPEECH_KEY=
AZURE_SPEECH_REGION=
OPENCLAW_API_URL=
```

---

## 🚀 Running

### Install Dependencies

```bash
npm install
pip install -r requirements.txt
```

### Start Backend

```bash
python backend/openclaw_bridge.py
```

### Start Frontend

```bash
npm run dev
```

---

## 🎯 Project Goals

- Provide a modern interface for OpenClaw
- Integrate Azure AI Foundry as the intelligence layer
- Integrate Azure Speech Services for natural voice interaction
- Create a desktop AI assistant experience
- Simplify access to advanced AI agent workflows

---

## 🔮 Future Roadmap

### V1 ✅
- [x] OpenClaw integration
- [x] Azure Foundry integration
- [x] Azure TTS integration
- [x] Chat interface

### V2 🔄
- [ ] Wake word detection
- [ ] Memory system
- [ ] Voice-only mode
- [ ] Multi-model support

### V3 🔮
- [ ] Vision support
- [ ] Desktop automation
- [ ] Plugin system
- [ ] Mobile companion app

---

## 👨‍💻 Author

**baba_yaga**  
*Cloud Computing • Azure • DevOps • AI Automation*

> Bringing together OpenClaw, Azure AI, and modern desktop experiences.