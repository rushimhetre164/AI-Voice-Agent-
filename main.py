import speech_recognition as sr
import pyttsx3
import threading
import os
import time
import queue
import sys

from actions import execute_action
from overlay import AlexaIndicator
from ai_engine import ai_chat

# ---------------- CONFIG ----------------
WAKE_WORD = "alexa"

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
if not os.path.exists(CHROME_PATH):
    CHROME_PATH = r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"

agent_permanently_activated = False
is_speaking = False
last_command = ""

status_queue = queue.Queue()
tts_queue = queue.Queue()

# ---------------- TTS SETUP ----------------
engine = pyttsx3.init(driverName="sapi5")
engine.setProperty("rate", 210)
engine.startLoop(False)


def tts_worker():
    global is_speaking

    while True:
        text = tts_queue.get()
        if text is None:
            break

        is_speaking = True
        status_queue.put("speaking")
        print(f"Alexa: {text}")

        engine.say(text)

        while engine.isBusy():
            engine.iterate()
            time.sleep(0.01)

        is_speaking = False
        status_queue.put("idle")


tts_thread = threading.Thread(target=tts_worker)
tts_thread.start()


def speak(text):
    if text:
        tts_queue.put(text)


# ---------------- LISTENER ----------------
def start_listening():
    global agent_permanently_activated, last_command, is_speaking

    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 400
    recognizer.dynamic_energy_threshold = True
    recognizer.pause_threshold = 0.8

    mic = sr.Microphone()

    with mic as source:
        print(">>> Calibrating Microphone...")
        recognizer.adjust_for_ambient_noise(source, duration=1.0)

    def callback(recognizer, audio):
        global agent_permanently_activated, last_command, is_speaking

        if is_speaking:
            return

        status_queue.put("listening")

        try:
            raw_val = recognizer.recognize_google(audio).lower().strip()
            print(f"Heard: {raw_val}")

            # WAKE WORD ONLY
            if raw_val.startswith(WAKE_WORD):
                agent_permanently_activated = True
                speak("Active. How can I help you?")
                status_queue.put("idle")
                return

            # REMOVE WAKE WORD PREFIX
            val = raw_val
            if raw_val.startswith(WAKE_WORD + " "):
                val = raw_val.replace(WAKE_WORD, "", 1).strip()

            print(f"Heard (command): {val}")

            # ANTI ECHO
            if "go to sleep" in val:
                speak("Offline. say wake up word to active ")
                agent_permanently_activated = False
                status_queue.put("idle")
                return

            last_command = val

            if not val:
                status_queue.put("idle")
                return

            # HARD BLOCK WHEN OFFLINE
            if not agent_permanently_activated:
                print("Assistant is offline. Ignoring command.")
                status_queue.put("idle")
                return

            # STOP COMMAND
            if val == "exit" or val == "stop assistant":
                speak("Shutting down.")
                os._exit(0)    

           

            # MULTI COMMAND SUPPORT
            commands = val.split(" and ") if " and " in val else [val]

            for cmd in commands:
                cmd = cmd.strip()
                print(f"Processing: {cmd}")

                result = execute_action(cmd, speak, CHROME_PATH)

                # SLEEP COMMAND
                if result == "DEACTIVATE":
                    agent_permanently_activated = False
                    speak("Going offline. Say Alexa to wake me up.")
                    status_queue.put("offline")
                    return

                # AI FALLBACK
                if not result:
                    ai_result = ai_chat(cmd)
                    intent = ai_result.get("intent")

                    if intent == "search":
                        execute_action(
                            f"search {ai_result.get('query','')}",
                            speak,
                            CHROME_PATH
                        )

                    elif intent == "open_app":
                        execute_action(
                            f"open {ai_result.get('app','')}",
                            speak,
                            CHROME_PATH
                        )

                    elif intent == "say":
                        speak(ai_result.get("text", "Okay"))

                    else:
                        speak("I didn't understand that.")

                time.sleep(0.2)

            status_queue.put("idle")

        except sr.UnknownValueError:
            status_queue.put("idle")

        except Exception as e:
            print("Listener error:", e)
            status_queue.put("idle")

    try:
        stop_listener = recognizer.listen_in_background(
        mic, callback, phrase_time_limit=8
        )
    except Exception as e:
        print("Microphone start error:", e)
        return None

    

    print(">>> Alexa LIVE. Waiting for wake word...")
    return stop_listener


# ---------------- MAIN ----------------
if __name__ == "__main__":
    indicator = AlexaIndicator()

    def update_gui():
        try:
            while True:
                state = status_queue.get_nowait()
                indicator.update_status(state)
        except queue.Empty:
            pass

        indicator.root.after(100, update_gui)

    stop_listener = start_listening()
    status_queue.put("idle")
    update_gui()

    try:
        indicator.root.mainloop()

    except KeyboardInterrupt:
        print("\n[INFO] Shutting down voice agent...")

        # STOP VOICE LISTENER
        try:
            stop_listener(wait_for_stop=False)
        except:
            pass

        # STOP TTS ENGINE
        try:
            tts_queue.put(None)
            engine.stop()
            engine.endLoop()
        except:
            pass

        # CLOSE GUI
        try:
            indicator.root.quit()
            indicator.root.destroy()
        except:
            pass

        sys.exit(0)
