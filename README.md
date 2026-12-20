# 🤖 F.R.I.D.A.Y. / JARVIS — AI-Powered Windows Voice Assistant

A personal Windows desktop voice assistant built with Python and the Google Gemini API. Powered by Gemini function calling, it listens to natural voice commands and automates PC tasks, monitors system stats, controls media, and responds with a natural neural voice.

## ✨ Features
- **AI Function Calling:** Uses the `google-genai` SDK (`gemini-3.5-flash-lite`) to intelligently decide when to answer questions or execute PC automation tools.
- **Natural Neural Voice:** Uses Microsoft Edge TTS (`en-IE-EmilyNeural`) with `pygame` for smooth, low-latency audio playback.
- **App Control:** Open or force-close Windows apps (Chrome, VS Code, Spotify, Steam, Terminal, Settings, Task Manager, etc.).
- **Web & Browser Automation:** Search Google or YouTube and open any website hands-free.
- **System Monitoring:** Real-time CPU usage, RAM usage, battery status, and current time via `psutil`.
- **Media, Input & Screenshots:** Control volume/playback, type text into active windows, trigger keyboard hotkeys, and save screenshots directly to the Desktop using `pyautogui`.
- **Power Management:** Lock, sleep, restart, or shut down your Windows PC via voice.

## 🛠️ Tech Stack
- **Language:** Python 3.12
- **AI Engine:** `google-genai`
- **Speech-to-Text:** `SpeechRecognition` + `PyAudio`
- **Text-to-Speech:** `edge-tts` + `pygame`
- **OS & Automation:** `pyautogui`, `psutil`

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/<rupesh prajapati>/friday-ai-assistant.git
cd friday-ai-assistant
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```
*(Windows tip: Python 3.12 is recommended so `PyAudio` installs cleanly without needing manual C++ build tools.)*

### 3. Set your Gemini API Key
Set your API key as an environment variable in PowerShell (never hardcode it in the script):
```powershell
$env:GEMINI_API_KEY="your_api_key_here"
```

### 4. Run the assistant
```bash
python friday.py
```

## 📌 Future Improvements
- Adding a background system tray mode so it stays active without an open terminal window.
- Continuous local wake-word detection.
- Local file search and email automation.

## 👤 Author
**Rupesh Prajapati**
- LinkedIn: (https://www.linkedin.com/in/rupesh-prajapati-96463b431/)
- GitHub: (https://github.com/rohit161206-sys/friday-ai-assistant)
