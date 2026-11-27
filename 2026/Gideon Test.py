import sys
import time


# =========================
# CONFIG
# =========================
SECRET_CODE = "1234"  # SOS unlock code
API_KEY = "676ebc8868d046dc914131347253009"  # Weather API key
LOCK_FILE = "lock_state.txt"



# Supported languages for translation
LANGUAGES = {
    "english": "en",
    "spanish": "es",
    "french": "fr",
    "german": "de",
    "italian": "it",
    "greek": "el",
    "japanese": "ja",
    "chinese": "zh-cn",
    "russian": "ru",
    "portuguese": "pt",
    "arabic": "ar",
    "hindi": "hi",
    "turkish": "tr"
}

# =========================
# UTILS
# =========================
def slow_type(text, delay=0.02):
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
    print()

def gideon_say(message):
    slow_type(f"Gideon: {message}")

def is_math_expression(s):
    allowed_chars = "0123456789+-*/(). "
    return all(c in allowed_chars for c in s) and any(c.isdigit() for c in s)

# =========================
# LOCK SYSTEM
# =========================
def is_locked():
    try:
        with open(LOCK_FILE, "r") as f:
            return f.read().strip() == "locked"
    except FileNotFoundError:
        return False

def set_locked():
    with open(LOCK_FILE, "w") as f:
        f.write("locked")

def clear_locked():
    with open(LOCK_FILE, "w") as f:
        f.write("unlocked")

# =========================
# FEATURES
# =========================
def keyword_unlock():
    max_wrong = 3
    wrong = 0
    while wrong < max_wrong:
        kw = input("Enter keyword: ").strip().lower()
        if kw == "pineapple":
            gideon_say("Access granted.")
            return "Achilleas"
        elif kw == "apple":
            gideon_say("Access granted.")
            return "George"
        else:
            wrong += 1
            remaining = max_wrong - wrong
            if remaining > 0:
                gideon_say(f"Wrong keyword. {remaining} attempt(s) left.\n")
            else:
                gideon_say("Too many wrong attempts — system locked.")
                sys.exit()

def greeting_system(user_name):
    gideon_say(f"Hello {user_name}, welcome to the system!")
    gideon_say("The AI is now ready to assist you.")


# =========================
# AI LOOP
# =========================
def ai_loop(user_name):
    gideon_say(f"\nHello {user_name}, you can ask me anything. Type 'exit' to quit.")
    while True:
        user_input = input("Ask me something: ").strip()

        if user_input.lower() == "exit":
            gideon_say("Goodbye!")
            break

        # SOS Lock
        if user_input.lower() == "sos":
            gideon_say("SOS activated! AI is locked.")
            attempts = 3
            while attempts > 0:
                code = input("Enter unlock code: ").strip()
                if code == SECRET_CODE:
                    gideon_say("AI unlocked. You may continue.")
                    break
                else:
                    attempts -= 1
                    gideon_say(f"Wrong code. {attempts} attempt(s) left.")
            else:
                gideon_say("Too many wrong attempts. System locked permanently until restart.")
                set_locked()
                sys.exit()

        

    

    
        

        # Math solver
        elif is_math_expression(user_input):
            try:
                answer = eval(user_input)
                gideon_say(f"The answer is: {answer}")
            except Exception as e:
                gideon_say(f"Error solving the equation: {e}")

        else:
            gideon_say("I can help with math, weather, Wikipedia, jokes, translation, or type 'exit' to quit.")

# =========================
# MAIN PROGRAM
# =========================
if __name__ == "__main__":
    if is_locked():
        gideon_say("System is locked due to failed SOS attempts.")
        attempts = 3
        while attempts > 0:
            code = input("Enter unlock code: ").strip()
            if code == SECRET_CODE:
                gideon_say("System unlocked.")
                clear_locked()
                break
            else:
                attempts -= 1
                gideon_say(f"Wrong code. {attempts} attempt(s) left.")
        else:
            gideon_say("Too many wrong attempts. Still locked.")
            sys.exit()
    else:
        user = keyword_unlock()
        greeting_system(user)
        time.sleep(1)
        gideon_say(f"Hello {user}, I'm your virtual AI, Gideon!")
        time.sleep(1)
        ai_loop(user)

