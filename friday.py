import asyncio
import datetime
import os
import subprocess
import time
import webbrowser

import edge_tts
import psutil
import pyautogui

import pygame
import speech_recognition as sr
from google import genai
from google.genai import types

# ==================== CONFIGURATION ====================
VOICE = "en-IE-EmilyNeural"  # Irish female voice (closest to F.R.I.D.A.Y.)
WAKE_WORD = "friday"
AUDIO_FILE = "friday_reply.mp3"

SYSTEM_PROMPT = """
You are JARVIS, a sharp, loyal, and efficient personal AI assistant running on the user's Windows PC.
Address the user as "Sir".
Keep your spoken responses concise (1 to 2 sentences) unless the user asks for a detailed explanation.
Always use the provided tools to control the PC whenever the user asks to open/close apps, check system stats,
control media/volume, take screenshots, type text, search the web, or manage power.
"""

# ==================== VOICE ENGINE (TTS & STT) ====================
pygame.mixer.init()

async def _generate_speech(text: str):
    communicate = edge_tts.Communicate(text, VOICE, rate="+5%")
    await communicate.save(AUDIO_FILE)

def speak(text: str):
    print(f"\nJARVIS: {text}")
    try:
        asyncio.run(_generate_speech(text))
        pygame.mixer.music.load(AUDIO_FILE)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            time.sleep(0.1)
        pygame.mixer.music.unload()
    except Exception as e:
        print(f"[Audio Error]: {e}")

def listen() -> str:
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("\nListening...")
        recognizer.pause_threshold = 0.8
        recognizer.adjust_for_ambient_noise(source, duration=0.4)
        try:
            audio = recognizer.listen(source, timeout=6, phrase_time_limit=10)
            command = recognizer.recognize_google(audio, language="en-IN")
            print(f"You: {command}")
            return command
        except sr.WaitTimeoutError:
            return ""
        except sr.UnknownValueError:
            return ""
        except sr.RequestError:
            print("[Speech API unavailable]")
            return ""

# ==================== PC AUTOMATION TOOLS ====================
APP_PATHS = {
    "chrome": "chrome",
    "notepad": "notepad",
    "calculator": "calc",
    "cmd": "cmd",
    "terminal": "wt",
    "explorer": "explorer",
    "vs code": "code",
    "vscode": "code",
    "spotify": "spotify",
    "steam": "steam",
    "settings": "ms-settings:",
    "task manager": "taskmgr",
}

def open_application(app_name: str) -> str:
    """Opens a Windows application by name (e.g., chrome, vs code, notepad, calculator, steam, spotify, settings)."""
    key = app_name.lower().strip()
    target = APP_PATHS.get(key, key)
    try:
        os.startfile(target)
        return f"Opened {app_name}."
    except Exception:
        try:
            subprocess.Popen(target, shell=True)
            return f"Launched {app_name}."
        except Exception as e:
            return f"Could not open {app_name}: {e}"

def close_application(app_name: str) -> str:
    """Force-closes a running Windows application by its process name (e.g., chrome, notepad, spotify)."""
    proc_name = app_name.lower().strip()
    if not proc_name.endswith(".exe"):
        proc_name += ".exe"
    result = os.system(f"taskkill /f /im {proc_name} >nul 2>&1")
    return f"Closed {app_name}." if result == 0 else f"{app_name} does not appear to be running."

def search_web(query: str, site: str = "google") -> str:
    """Searches Google or YouTube in the default browser. site can be 'google' or 'youtube'."""
    q = query.replace(" ", "+")
    if site.lower() == "youtube":
        url = f"https://www.youtube.com/results?search_query={q}"
    else:
        url = f"https://www.google.com/search?q={q}"
    webbrowser.open(url)
    return f"Opened {site} search for '{query}'."

def open_website(url: str) -> str:
    """Opens any website URL in the default browser."""
    if not url.startswith("http"):
        url = "https://" + url
    webbrowser.open(url)
    return f"Opened {url}."

def get_system_status() -> str:
    """Returns current CPU usage, RAM usage, battery percentage, and current time."""
    cpu = psutil.cpu_percent(interval=0.5)
    ram = psutil.virtual_memory().percent
    battery = psutil.sensors_battery()
    bat_str = f"{battery.percent}% ({'charging' if battery.power_plugged else 'on battery'})" if battery else "Desktop/AC"
    now = datetime.datetime.now().strftime("%I:%M %p")
    return f"Time: {now} | CPU: {cpu}% | RAM: {ram}% | Battery: {bat_str}"

def control_media(action: str) -> str:
    """Controls system volume and media playback. action: 'volume_up', 'volume_down', 'mute', 'play_pause', 'next', 'previous'."""
    actions = {
        "volume_up": lambda: [pyautogui.press("volumeup") for _ in range(5)],
        "volume_down": lambda: [pyautogui.press("volumedown") for _ in range(5)],
        "mute": lambda: pyautogui.press("volumemute"),
        "play_pause": lambda: pyautogui.press("playpause"),
        "next": lambda: pyautogui.press("nexttrack"),
        "previous": lambda: pyautogui.press("prevtrack"),
    }
    fn = actions.get(action.lower())
    if fn:
        fn()
        return f"Executed media action: {action}."
    return f"Unknown media action: {action}."

def take_screenshot() -> str:
    """Takes a screenshot and saves it to the Desktop."""
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    filename = f"screenshot_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    path = os.path.join(desktop, filename)
    pyautogui.screenshot(path)
    return f"Screenshot saved to Desktop as {filename}."

def type_text(text: str, press_enter: bool = False) -> str:
    """Types text into the currently active window."""
    pyautogui.write(text, interval=0.03)
    if press_enter:
        pyautogui.press("enter")
    return "Text typed."

def press_hotkey(keys: str) -> str:
    """Presses a keyboard shortcut like 'ctrl+c', 'alt+tab', 'win+d' (minimize all), or 'alt+f4'."""
    key_list = [k.strip().lower() for k in keys.split("+")]
    pyautogui.hotkey(*key_list)
    return f"Pressed hotkey: {keys}."

def system_power(action: str) -> str:
    """Controls PC power. action: 'lock', 'sleep', 'shutdown', 'restart'."""
    act = action.lower().strip()
    if act == "lock":
        os.system("rundll32.exe user32.dll,LockWorkStation")
        return "Workstation locked."
    elif act == "sleep":
        os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
        return "Putting system to sleep."
    elif act == "shutdown":
        os.system("shutdown /s /t 10")
        return "Shutting down in 10 seconds. Run 'shutdown /a' to cancel."
    elif act == "restart":
        os.system("shutdown /r /t 10")
        return "Restarting in 10 seconds."
    return "Invalid power action."

# ==================== MAIN JARVIS LOOP ====================
def main():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: Set your GEMINI_API_KEY environment variable first.")
        return

    client = genai.Client(api_key=api_key)
    tools = [
        open_application,
        close_application,
        search_web,
        open_website,
        get_system_status,
        control_media,
        take_screenshot,
        type_text,
        press_hotkey,
        system_power,
    ]

    chat = client.chats.create(
        model="gemini-3.5-flash-lite",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=tools,
        ),
    )

    speak("All systems online. Yes Sir, how can I help you?")

    while True:
        # Switch to input("You: ") if you want to test without a microphone
        user_input = listen()

        if not user_input:
            continue

        if any(word in user_input.lower() for word in ["exit", "goodbye", "go to sleep jarvis", "shut down jarvis"]):
            speak("Powering down. Goodbye, Sir.")
            break

        try:
            response = chat.send_message(user_input)
            if response.text:
                speak(response.text)
        except Exception as e:
            print(f"[Error]: {e}")
            speak("I encountered a system error, Sir.")

if __name__ == "__main__":
    main()
