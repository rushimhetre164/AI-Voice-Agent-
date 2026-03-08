import pyautogui
import time
import subprocess
import urllib.parse
import pygetwindow as gw
import win32gui
import win32con
import psutil
import brain  # This links the two files
from datetime import datetime


# --------------------------------------------------
# SYSTEM APP MAP
# --------------------------------------------------
SYSTEM_APPS = {
    "calculator": "calc",
    "calc": "calc",
    "notepad": "notepad",
    "cmd": "cmd",
    "command prompt": "cmd",
    "powershell": "powershell",
    "file explorer": "explorer",
    "explorer": "explorer",
    "control panel": "control",
    "paint": "explorer shell:AppsFolder\\Microsoft.Paint_8wekyb3d8bbwe!App",
    "mspaint": "explorer shell:AppsFolder\\Microsoft.Paint_8wekyb3d8bbwe!App",
    "settings": "start ms-settings:",
    "camera": "explorer shell:AppsFolder\\Microsoft.WindowsCamera_8wekyb3d8bbwe!App",
    "word": "winword",
    "excel": "excel",
}
# --------------------------------------------------
# PROCESS NAME MAP (FOR CLOSING APPS)
# --------------------------------------------------
PROCESS_NAMES = {
    "calculator": "CalculatorApp.exe",
    "notepad": "notepad.exe",
    "chrome": "chrome.exe",
    "word": "WINWORD.EXE",
    "excel": "EXCEL.EXE",
    "cmd": "cmd.exe",
    "powershell": "powershell.exe",
}


# --------------------------------------------------
# PROCESS CHECK
# --------------------------------------------------
def is_chrome_running():
    for process in psutil.process_iter(["name"]):
        if process.info["name"] and "chrome" in process.info["name"].lower():
            return True
    return False


# --------------------------------------------------
# WINDOW HELPERS
# --------------------------------------------------
def ensure_smooth_maximize():
    try:
        windows = gw.getWindowsWithTitle("Google Chrome")
        if windows:
            chrome = windows[0]
            hwnd = chrome._hWnd
            win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
            win32gui.SetForegroundWindow(hwnd)
            return True
    except:
        pass
    return False


def bring_app_to_front(app_name, timeout=5):
    end_time = time.time() + timeout
    while time.time() < end_time:
        windows = gw.getWindowsWithTitle(app_name)
        if windows:
            try:
                win = windows[0]
                win.restore()
                win.activate()
                win.maximize()
            except:
                pass
            return True
        time.sleep(0.3)
    return False


# --------------------------------------------------
# TAB CONTROL
# --------------------------------------------------
def switch_tab(direction="next"):
    if not is_chrome_running():
        return False

    if not ensure_smooth_maximize():
        return False

    time.sleep(0.3)

    if direction == "next":
        pyautogui.hotkey("ctrl", "tab")
    else:
        pyautogui.hotkey("ctrl", "shift", "tab")

    return True


# --------------------------------------------------
# COMMAND ENGINE
# --------------------------------------------------
def execute_action(text, speak, CHROME_PATH):

    text = text.lower().strip()

    # --- PRIORITY 1: AI QUESTIONS ---
    # If the sentence starts with a question word, send it straight to Groq
    question_words = ["what", "who", "how", "why", "when", "can", "give", "tell"]
    if any(text.startswith(word) for word in question_words):
        print(f"Logic: Question detected. Asking Groq AI...")
        ai_answer = brain.get_ai_response(text)
        speak(ai_answer)
        return True

        # ==================================================
# NEW: CHROME SPECIFIC (Move this ABOVE the "fill" synonyms)
# ==================================================
    # Use this block at the very top of your execute_action function
    if "chrome settings" in text:
        speak("Opening Chrome settings.")
        if ensure_smooth_maximize():
            # 1. Focus the address bar (Ctrl + L)
            pyautogui.hotkey('ctrl', 'l') 
            time.sleep(0.3)
            # 2. Type the settings URL
            pyautogui.write('chrome://settings')
            time.sleep(0.2)
            # 3. Press Enter to navigate
            pyautogui.press('enter')
            return True
    # Use split() to check for exact words only
    words = text.split()
    
    if "menu" in words or "dots" in words:
        if any(x in text for x in ["3 dots", "three dots", "chrome menu"]):
            speak("Opening Chrome menu.")
            if ensure_smooth_maximize():
                pyautogui.hotkey('alt', 'f')
                return True 

    # ==================================================
    # YOUTUBE SEARCH (Flexible Query)
    # ==================================================
    if "on youtube" in text:
        # Example: "different types of ai agents on youtube"
        # This removes "on youtube" and "search for" to get the clean query
        query = text.replace("on youtube", "").replace("search for", "").replace("find", "").strip()
        
        if query:
            speak(f"Searching YouTube for {query}")
            url = f"https://www.youtube.com/results?search_query={urllib.parse.quote_plus(query)}"
            
            # Open Chrome with the search results
            subprocess.Popen([CHROME_PATH, "--start-maximized", url])
            
            # Since you want to see the "results," we don't click the first video automatically.
            # But we can scroll down a bit so you can see the options.
            time.sleep(4)
            if ensure_smooth_maximize():
                pyautogui.scroll(-500) 
            return True            

 # ==================================================
    # YOUTUBE PLAY (Final Version - Mouse + Keyboard)
    # ==================================================
    if "play" in text and "youtube" in text:
        song_query = text.replace("open youtube and", "").replace("play song", "").replace("play", "").replace("on youtube", "").strip()
        
        if song_query:
            speak(f"Playing {song_query} on YouTube.")
            search_url = f"https://www.youtube.com/results?search_query={urllib.parse.quote_plus(song_query)}"
            
            # Open Chrome
            subprocess.Popen([CHROME_PATH, "--start-maximized", search_url])
            
            # Wait 7 seconds for the page and those "Filter Chips" to load
            time.sleep(7) 
            
            if ensure_smooth_maximize():
                # 1. Force close the search dropdown and focus issues
                pyautogui.press('esc', presses=3, interval=0.2)
                time.sleep(0.5)
                
                # 2. CLICK THE FIRST VIDEO
                # On a standard 1920x1080 maximized screen:
                # The first video thumbnail is roughly at X=600, Y=400
                # We use 'click' because 'Tab' is being blocked by the filters
                pyautogui.click(600, 400) 
                
                # 3. Backup: Press Enter just in case the click highlighted it
                pyautogui.press('enter')
                
            return True

# ==================================================
# CLOSE APPLICATION
# ==================================================
    if text.startswith("close "):
        target = text.replace("close ", "", 1).strip()
        
        if target in PROCESS_NAMES:
            speak(f"Closing {target}")

            for process in psutil.process_iter(["name"]):
                try:
                    if process.info["name"] and process.info["name"].lower() == PROCESS_NAMES[target].lower():
                        process.terminate()
                except:
                    pass
            return True

    # ---------------- MULTI COMMAND SUPPORT ----------------
    if " and " in text:
        parts = text.split(" and ")
        for part in parts:
            execute_action(part.strip(), speak, CHROME_PATH)
        return True

    # ---------------- SLEEP ----------------
    if text in ["go to sleep", "stop listening"]:
        return "DEACTIVATE"

    if not text:
        return True

    print(f"Logic: Processing command -> '{text}'")

 # --- SECTION: TAB & BROWSER CONTROLS ---
    if "close" in text and "tab" in text:
        speak("Closing the current tab.")
        if ensure_smooth_maximize():
            pyautogui.hotkey('ctrl', 'w')
            return True

    if "refresh" in text or "reload" in text:
        speak("Refreshing page.")
        if ensure_smooth_maximize():
            pyautogui.press('f5')
        return True


    if "go back" in text:
        speak("Going back.")
        if ensure_smooth_maximize():
            pyautogui.hotkey('alt', 'left')
        return True


    if "go forward" in text:
        speak("Going forward.")
        if ensure_smooth_maximize():
            pyautogui.hotkey('alt', 'right')
        return True


    # --- SECTION: SCROLLING LOGIC ---
    if "scroll down" in text:
        speak("Scrolling down.")
        pyautogui.scroll(-1000)
        return True


    if "scroll up" in text:
        speak("Scrolling up.")
        pyautogui.scroll(1000)
        return True

       # ---------------- SWITCH APP ----------------
    if "switch app" in text or "next app" in text:
        speak("Switching application")
        pyautogui.hotkey("alt", "tab")
        return True




    # ==================================================
    # 1️⃣ GOOGLE SEARCH
    # ==================================================

    if text.startswith("search "):
        query = text.replace("search ", "", 1).strip()
        speak(f"Searching Google for {query}")
        url = f"https://www.google.com/search?q={urllib.parse.quote_plus(query)}"
        subprocess.Popen([CHROME_PATH, "--start-maximized", url])
        return True

    if text.startswith("open google search "):
        query = text.replace("open google search ", "", 1).strip()
        speak(f"Searching Google for {query}")
        url = f"https://www.google.com/search?q={urllib.parse.quote_plus(query)}"
        subprocess.Popen([CHROME_PATH, "--start-maximized", url])
        return True


   # --- SECTION: SYNONYM HANDLING ---
    fill_synonyms = ["fill", "chill", "kill", "feel", "phil", "free", "type", "put", "set"]
    for word in fill_synonyms:
        if word in text:
            text = text.replace(word, "fill")
            break


  # --- SECTION: INTERNAL SITE NAVIGATION ---
    nav_map = {
        "home": "home", "service": "services", "project": "projects",
        "career": "career", "blog": "blog", "about": "about us",
        "contact": "contact us", "login": "login", "signup": "sign up"
    }
    for keyword, site_text in nav_map.items():
        if keyword in text:
            speak(f"Navigating to {site_text}.")
            if ensure_smooth_maximize():
                pyautogui.press('esc')
                time.sleep(0.2)
                pyautogui.hotkey('ctrl', 'f')
                time.sleep(0.4)
                pyautogui.write(site_text)
                time.sleep(0.6) 
                pyautogui.press('enter')
                time.sleep(0.2)
                pyautogui.press('esc')
                time.sleep(0.2)
                pyautogui.press('enter')
                return True


    # --- SECTION: MULTI-MATCH CLICKER ---
    if "click" in text and not any(x in text for x in ["result", "website", "link"]):
        words = text.split()
        filtered_words = [w for w in words if w not in ["click", "on"]]
        raw_target = " ".join(filtered_words).strip()
        occurrence = 1
        if any(x in raw_target for x in ["1st", "first"]): occurrence = 1
        elif any(x in raw_target for x in ["2nd", "second"]): occurrence = 2
        elif any(x in raw_target for x in ["3rd", "third"]): occurrence = 3
        
        clean_target = raw_target
        ordinals = ["1st", "first", "2nd", "second", "3rd", "third"]
        for word in ordinals:
            clean_target = clean_target.replace(word, "").strip()

        if clean_target:
            speak(f"Clicking {clean_target}.")
            if ensure_smooth_maximize():
                pyautogui.press('esc')
                time.sleep(0.2)
                pyautogui.hotkey('ctrl', 'f')
                time.sleep(0.4)
                pyautogui.write(clean_target)
                time.sleep(0.5)
                if occurrence > 1:
                    for _ in range(occurrence - 1):
                        pyautogui.press('enter') 
                        time.sleep(0.3)
                pyautogui.press('esc')
                time.sleep(0.3)
                pyautogui.press('enter')
                return True


    # --- SECTION: FORM FILLING ---
    if "fill" in text or " as " in text:
        clean_text = text.replace("fill", "").replace("the", "").replace("address", "").strip()
        if " as " in clean_text:
            parts = clean_text.split("as")
            target_field = parts[0].strip()
            content = parts[1].strip()
        else:
            words = clean_text.split()
            target_field = words[0] if len(words) > 0 else ""
            content = " ".join(words[1:]) if len(words) > 1 else ""

        if target_field and content:
            clean_content = content.lower()
            clean_content = clean_content.replace("at the rate", "@").replace(" at ", "@").replace("at rate", "@").replace(" dot ", ".").replace(" ", "")
            
            speak(f"Filling {target_field}.")
            if ensure_smooth_maximize():
                pyautogui.press('esc')
                time.sleep(0.2)
                pyautogui.hotkey('ctrl', 'f')
                time.sleep(0.3)
                pyautogui.write(target_field)
                time.sleep(0.5)
                pyautogui.press('esc')
                time.sleep(0.2)
                pyautogui.press('tab') 
                time.sleep(0.2)
                pyautogui.hotkey('ctrl', 'a')
                pyautogui.press('backspace')
                pyautogui.write(clean_content, interval=0.1) 
            return True


    # --- SECTION: GOOGLE SEARCH TABS ---
    tabs = ["shopping", "images", "videos", "news", "maps", "ai mode", "all"]
    if any(word in text for word in tabs):
        target = text.replace("go to ", "").replace("open ", "").replace("click ", "").strip()
        speak(f"Switching to {target}")
        if ensure_smooth_maximize():
            pyautogui.press('esc')
            pyautogui.hotkey('ctrl', 'f')
            time.sleep(0.3)
            pyautogui.write(target)
            time.sleep(0.5)
            pyautogui.press('enter')
            pyautogui.press('esc') 
            time.sleep(0.2)
            pyautogui.press('enter')
            return True


    # --- SECTION: GOOGLE RESULT CLICKER ---
    if "click first website" in text:
        speak("Opening the first website.")
        pyautogui.scroll(-200)
        pyautogui.press('tab', presses=15)
        pyautogui.press('enter')
        return True


    if "open" in text or "click" in text:
        if any(word in text for word in ["first", "1st", "second", "2nd", "third", "3rd", "result"]):
            target_index = 1
            if "second" in text or "2nd" in text: target_index = 2
            if "third" in text or "3rd" in text: target_index = 3
            
            speak(f"Locating result {target_index}.")
            if ensure_smooth_maximize():
                pyautogui.hotkey('ctrl', 'home')
                time.sleep(0.5)
                patterns = ["https:/", "www.", ".com"]
                for pattern in patterns:
                    pyautogui.press('esc')
                    pyautogui.hotkey('ctrl', 'f')
                    time.sleep(0.4)
                    pyautogui.write(pattern)
                    time.sleep(0.5)
                    if target_index > 1:
                        for _ in range(target_index - 1):
                            pyautogui.press('enter')
                            time.sleep(0.3)
                    pyautogui.press('esc')
                    time.sleep(0.2)
                    pyautogui.scroll(-200)
                    time.sleep(0.4)
                    pyautogui.press('enter')
                    return True

    # ==================================================
    # 2️⃣ YOUTUBE
    # ==================================================

    if "youtube" in text:
        if "search" in text:
            query = text.replace("youtube", "").replace("search", "").strip()
            speak(f"Searching YouTube for {query}")
            url = f"https://www.youtube.com/results?search_query={urllib.parse.quote_plus(query)}"
        else:
            speak("Opening YouTube")
            url = "https://www.youtube.com"

        subprocess.Popen([CHROME_PATH, "--start-maximized", url])
        return True

    # ==================================================
    # 3️⃣ OPEN CHROME
    # ==================================================

    if text == "open chrome":
        speak("Opening Google Chrome")
        subprocess.Popen([CHROME_PATH, "--start-maximized"])
        return True

    # ==================================================
    # 4️⃣ SYSTEM APPS
    # ==================================================

    if text.startswith("open "):
        target = text.replace("open ", "", 1).strip()

        if target in SYSTEM_APPS:
            speak(f"Opening {target}")
            subprocess.Popen(SYSTEM_APPS[target], shell=True)
            bring_app_to_front(target)
            return True

    # ==================================================
    # 5️⃣ TAB CONTROL
    # ==================================================

    if "switch tab" in text or "next tab" in text:
        speak("Switching to next tab")
        if not switch_tab("next"):
            speak("Chrome is not running.")
        return True

    if "previous tab" in text:
        speak("Switching to previous tab")
        if not switch_tab("previous"):
            speak("Chrome is not running.")
        return True

    # ==================================================
    # 6️⃣ REFRESH / CLOSE TAB
    # ==================================================

    if "refresh" in text or "reload" in text:
        speak("Refreshing page")
        if ensure_smooth_maximize():
            pyautogui.press("f5")
        return True

        

   

    # ==================================================
    # 7️⃣ TIME / DATE
    # ==================================================

    if "time" in text:
        speak(f"The current time is {datetime.now().strftime('%I:%M %p')}")
        return True

    if "date" in text:
        speak(f"Today is {datetime.now().strftime('%A, %B %d')}")
        return True

    # ==================================================
    # 8️⃣ DESKTOP / SETTINGS
    # ==================================================

    if "desktop" in text:
        speak("Showing desktop")
        pyautogui.hotkey("win", "d")
        return True

    if "settings" in text:
        speak("Opening settings")
        subprocess.Popen("start ms-settings:", shell=True)
        return True


        

   # ... (all your other commands) ...

    # If nothing else matched, ask the AI
    ai_answer = brain.get_ai_response(text)
    speak(ai_answer)
    return True
