# 🎙️ REX-47 Voice Assistant

> **Repository `14`** · Natural language processing module providing Wake Word detection, Speech-to-Text (STT), and Text-to-Speech (TTS) capabilities.

[![Platform](https://img.shields.io/badge/Platform-AI%2FData-blue)]()
[![Language](https://img.shields.io/badge/Language-Python-3776AB?logo=python)]()
[![Framework](https://img.shields.io/badge/Framework-Whisper%20%7C%20CoquiTTS-FFD43B)]()
[![Status](https://img.shields.io/badge/Status-Active%20Development-green)]()

---

## 📋 Table of Contents

- [Overview](#-what-is-this-repository)
- [Architecture](#-architecture)
- [Features](#-features)
- [Getting Started](#-getting-started)
- [Dependencies](#-dependencies)
- [Related Repositories](#-related-repositories)

---

## 🧭 What Is This Repository?

The **Voice Assistant** service allows human operators to interact with REX-47 entirely hands-free. It listens to the onboard microphone array, transcribes speech into text, passes it to the Agent Runtime for decision-making, and then synthesizes a spoken response.

**Key Highlights:**
- ✅ **Offline Transcription:** Uses OpenAI's Whisper (running locally) to ensure privacy and low-latency speech recognition.
- ✅ **Custom Wake Word:** Integrates Porcupine for reliable "Hey Rex" wake word detection.
- ✅ **Expressive TTS:** Uses Coqui TTS to generate a natural, conversational voice rather than a robotic monotone.

---

## 🚀 Getting Started

### Prerequisites

- **Python** ≥ 3.10
- ALSA / PulseAudio drivers configured for the microphone array.

### Installation

```bash
git clone https://github.com/thathsarabandara/14-rex-voice-assistant.git
cd 14-rex-voice-assistant
pip install -r requirements.txt
```

### Running

```bash
python src/assistant.py
```

---

## 🔗 Related Repositories

- [15-rex-agent-runtime](../15-rex-agent-runtime) — Receives the transcribed text and generates the linguistic response.
