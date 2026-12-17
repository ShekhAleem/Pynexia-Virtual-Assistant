import tkinter as tk
import ctypes
import threading
from ctypes import cast, POINTER
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from comtypes import CLSCTX_ALL
from datetime import datetime, timedelta
import wikipedia
import requests
import re
from config import API_KEY, NEWS_API_KEY

from file_search import search_files
from file_opener import open_file


# ==========================================
# CREATE MAIN WINDOW
# ==========================================

root = tk.Tk()
root.title("My Virtual Assistant")
root.geometry("650x550")
root.configure(bg="#1e1e2f")


# ==========================================
# HEADING
# ==========================================

heading = tk.Label(
    root,
    text="MY VIRTUAL ASSISTANT",
    font=("Arial", 20, "bold"),
    bg="#1e1e2f",
    fg="white"
)
heading.pack(pady=20)


# ==========================================
# WELCOME MESSAGE
# ==========================================

welcome = tk.Label(
    root,
    text="Hello! How can I help you today?",
    font=("Arial", 13),
    bg="#1e1e2f",
    fg="lightblue"
)
welcome.pack(pady=5)


# ==========================================
# CHAT AREA
# ==========================================

chat_area = tk.Text(
    root,
    height=15,
    width=65,
    font=("Arial", 11),
    bg="#2b2b40",
    fg="white",
    state="disabled"
)
chat_area.pack(padx=15, pady=15)

chat_area.config(state="normal")
chat_area.insert(
    "end",
    "Assistant: Welcome! I am ready to help you.\n"
)
chat_area.config(state="disabled")

# ==========================================
# CLEAR CHAT FUNCTION
# ==========================================

def clear_chat():
    chat_area.config(state="normal")
    chat_area.delete("1.0", "end")
    chat_area.insert("end", "Assistant: Chat cleared! How can I help you?\n")
    chat_area.config(state="disabled")


clear_button = tk.Button(
    root,
    text="Clear Chat",
    font=("Arial", 10, "bold"),
    bg="#e74c3c",
    fg="white",
    command=clear_chat
)
clear_button.pack(pady=5)

# ==========================================
# INPUT FRAME
# ==========================================

input_frame = tk.Frame(
    root,
    bg="#1e1e2f"
)
input_frame.pack(pady=10)

command_entry = tk.Entry(
    input_frame,
    font=("Arial", 12),
    width=40
)
command_entry.pack(side="left", padx=5)


# ==========================================
# WEATHER FUNCTION
# ==========================================

def get_weather(city):

    try:
        url = "https://api.openweathermap.org/data/2.5/weather"

        params = {
            "q": city,
            "appid": API_KEY,
            "units": "metric"
        }

        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        if response.status_code == 404:
            return "City not found. Please enter a valid city name."

        if response.status_code == 401:
            return "Invalid or inactive API key. Please check your API key."

        response.raise_for_status()

        data = response.json()

        temperature = round(data["main"]["temp"])
        feels_like = round(data["main"]["feels_like"])
        humidity = data["main"]["humidity"]
        wind_speed = data["wind"]["speed"]
        condition = data["weather"][0]["description"]
        city_name = data["name"]
        country = data["sys"]["country"]

        weather_report = (
            f"Weather in {city_name}, {country}\n"
            f"Temperature: {temperature}°C\n"
            f"Feels Like: {feels_like}°C\n"
            f"Condition: {condition.title()}\n"
            f"Humidity: {humidity}%\n"
            f"Wind Speed: {wind_speed} m/s"
        )

        return weather_report

    except requests.exceptions.Timeout:
        return "Weather service timed out. Please try again."

    except requests.exceptions.HTTPError as e:
        return f"Weather API error: {e}"

    except requests.exceptions.RequestException:
        return "Unable to connect to the weather service."

    except Exception as e:
        return "Error: " + str(e)


# ==========================================
# NEWS FUNCTION
# ==========================================

def get_news(category="general"):

    try:
        url = "https://gnews.io/api/v4/top-headlines"

        params = {
            "category": category,
            "lang": "en",
            "country": "in",
            "max": 5,
            "apikey": NEWS_API_KEY
        }

        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        if response.status_code == 401:
            return "Invalid News API key. Please check your GNews API key."

        if response.status_code == 403:
            return "Your News API plan does not allow this request."

        response.raise_for_status()

        data = response.json()
        articles = data.get("articles", [])

        if not articles:
            return "Sorry, no news articles found."

        news_report = "Here are the latest news headlines:\n\n"

        for index, article in enumerate(articles, start=1):

            title = article.get("title", "No title available")
            source = article.get("source", {}).get("name", "Unknown source")

            news_report += (
                f"{index}. {title}\n"
                f"Source: {source}\n\n"
            )

        return news_report

    except requests.exceptions.Timeout:
        return "News service timed out. Please try again."

    except requests.exceptions.HTTPError as e:
        return f"News API error: {e}"

    except requests.exceptions.RequestException:
        return "Unable to connect to the News service."

    except Exception as e:
        return "Error: " + str(e)

# ==========================================
# REMINDER FUNCTION
# ==========================================

def show_notification(title, message):
    ctypes.windll.user32.MessageBoxW(
        0,
        message,
        title,
        0x40
    )


def set_reminder(task, minutes):

    try:
        if minutes <= 0:
            return "Please enter a reminder time greater than zero."

        def reminder_notification():

            show_notification(
                "Virtual Assistant Reminder",
                task
            )

        timer = threading.Timer(
            minutes * 60,
            reminder_notification
        )

        timer.daemon = True
        timer.start()

        return (
            f"Reminder set successfully! "
            f"I will remind you to {task} in {minutes} minute(s)."
        )

    except Exception as e:
        return "Reminder error: " + str(e)


# ==========================================
# ALARM FUNCTION
# ==========================================

def set_alarm(alarm_time):

    try:
        # Convert the entered time into a time object.
        alarm_time = datetime.strptime(
            alarm_time.strip().upper(),
            "%I:%M %p"
        ).time()

        now = datetime.now()

        # Create today's alarm date and time.
        alarm_datetime = datetime.combine(
            now.date(),
            alarm_time
        )

        # If the selected time has already passed, schedule it for tomorrow.
        if alarm_datetime <= now:
            alarm_datetime += timedelta(days=1)

        seconds_until_alarm = (alarm_datetime - now).total_seconds()

        def alarm_notification():
            show_notification(
                "Virtual Assistant Alarm",
                "Your alarm is ringing!"
            )

        timer = threading.Timer(
            seconds_until_alarm,
            alarm_notification
        )

        timer.daemon = True
        timer.start()

        return (
            "Alarm set successfully for "
            f"{alarm_datetime.strftime('%I:%M %p')}."
        )

    except ValueError:
        return "Invalid time format. Please use a time like 06:30 PM."

    except Exception as e:
        return "Alarm error: " + str(e)



# ==========================================
# VOLUME CONTROL FUNCTION
# ==========================================

def get_volume_controller():
    devices = AudioUtilities.GetSpeakers()

    volume = devices.EndpointVolume

    return volume


def control_volume(command):

    try:
        volume = get_volume_controller()

        current_volume = volume.GetMasterVolumeLevelScalar()

        if "increase volume" in command:
            new_volume = min(current_volume + 0.10, 1.0)
            volume.SetMasterVolumeLevelScalar(new_volume, None)
            return f"Volume increased to {int(new_volume * 100)}%."

        elif "decrease volume" in command:
            new_volume = max(current_volume - 0.10, 0.0)
            volume.SetMasterVolumeLevelScalar(new_volume, None)
            return f"Volume decreased to {int(new_volume * 100)}%."

        elif command in ["unmute volume", "unmute"]:
            volume.SetMute(0, None)
            return "Volume unmuted successfully."

        elif command in ["mute volume", "mute"]:
            volume.SetMute(1, None)
            return "Volume muted successfully."

        elif "set volume to" in command:
            match = re.search(r"set volume to (\d{1,3})", command)

            if match:
                percentage = int(match.group(1))

                if percentage < 0 or percentage > 100:
                    return "Please enter a volume between 0 and 100."

                volume.SetMasterVolumeLevelScalar(
                    percentage / 100,
                    None
                )

                return f"Volume set to {percentage}%."

            return "Please use: Set volume to 50"

        return "Sorry, I don't understand the volume command."

    except Exception as e:
        return "Volume control error: " + str(e)


# ==========================================
# SEND MESSAGE FUNCTION
# ==========================================

def send_message():

    message = command_entry.get().strip()

    if message == "":
        return

    chat_area.config(state="normal")

    current_time = datetime.now().strftime("%I:%M %p")
    chat_area.tag_config("user", foreground="#00BFFF")

    chat_area.insert(
        "end",
        f"You [{current_time}]: {message}\n",
        "user"
    )

    user_message = message.lower().strip()

    # ======================================
    # GREETINGS
    # ======================================

    if user_message in ["hello", "hi", "hii", "hey", "hiii"]:
        response = "Hello! Nice to meet you."

    elif "how are you" in user_message:
        response = "I am doing great! How can I help you?"

    elif "your name" in user_message:
        response = "I am your Virtual Assistant."

    elif user_message in ["bye", "goodbye", "see you"]:
        response = "Goodbye! Have a nice day."

    # ======================================
    # TIME
    # ======================================

    elif "time" in user_message:
        current_time = datetime.now().strftime("%I:%M %p")
        response = "Current time: " + current_time

    # ======================================
    # DATE
    # ======================================

    elif "date" in user_message:
        current_date = datetime.now().strftime("%d-%m-%Y")
        response = "Today's date: " + current_date

    # ======================================
    # WEATHER
    # ======================================

    elif "weather" in user_message:

        city = user_message.replace("weather", "").strip()

        if city.startswith("in "):
            city = city[3:].strip()

        if city.startswith("of "):
            city = city[3:].strip()

        if city == "":
            response = (
                "Please enter a city name.\n"
                "Example: Weather in Hyderabad"
            )

        else:
            response = get_weather(city)
            

    # ======================================
    # NEWS HEADLINES
    # ======================================

    elif "news" in user_message:

        if "technology" in user_message:
            response = get_news("technology")

        elif "sports" in user_message:
            response = get_news("sports")

        elif "business" in user_message:
            response = get_news("business")

        elif "science" in user_message:
            response = get_news("science")

        else:
            response = get_news("general")
    

    # ======================================
    # SYSTEM VOLUME CONTROL
    # ======================================

    elif (
        "increase volume" in user_message
        or "decrease volume" in user_message
        or user_message in ["mute volume", "unmute volume", "mute", "unmute"]
        or "set volume to" in user_message
        ):
        response = control_volume(user_message)


    # ======================================
    # DESKTOP REMINDERS
    # ======================================

    elif "remind me to" in user_message:

        try:
            pattern = r"remind me to (.+?) in (\d+) minutes?"
            match = re.search(pattern, user_message)

            if match:
                task = match.group(1).strip()
                minutes = int(match.group(2))

                if minutes <= 0:
                    response = "Please enter a reminder time greater than zero."

                else:
                    response = set_reminder(task, minutes)

            else:
                response = (
                    "Please use this format:\n"
                    "Remind me to study Python in 1 minute"
                )

        except Exception as e:
            response = "Reminder error: " + str(e)

    elif "set alarm for" in user_message:
        try:
            match = re.search(
                r"set alarm for (\d{1,2}:\d{2}\s*(?:am|pm))",
                user_message,
                re.IGNORECASE
            )

            if match:
                alarm_time = match.group(1).upper()
                response = set_alarm(alarm_time)
            else:
                response = "Please use this format: Set alarm for 06:30 PM"

        except Exception as e:
            response = "Alarm error: " + str(e)


    # ======================================
    # FILE SEARCH
    # ======================================

    elif "search for" in user_message or "find file" in user_message:

        if "search for" in user_message:
            search_name = user_message.replace("search for", "", 1).strip()

        else:
            search_name = user_message.replace("find file", "", 1).strip()

        if search_name:
            results = search_files(search_name)

            if isinstance(results, list) and results:
                response = "I found these files:\n\n" + "\n".join(results[:10])

            elif isinstance(results, list):
                response = f"Sorry, I couldn't find any file matching '{search_name}'."

            else:
                response = results

        else:
            response = "Please tell me which file you want to search for."


    # ======================================
    # SEARCH FILES BY EXTENSION
    # ======================================

    
    elif "search txt files" in user_message:

        results = search_files(extension=".txt")

        if results:
            response = "TXT files found:\n\n" + "\n".join(results)
        else:
            response = "No TXT files found."


    elif "search python files" in user_message:

        results = search_files(extension=".py")

        if results:
            response = "Python files found:\n\n" + "\n".join(results)
        else:
            response = "No Python files found."


    elif "search html files" in user_message:

        results = search_files(extension=".html")

        if results:
            response = "HTML files found:\n\n" + "\n".join(results)
        else:
            response = "No HTML files found."


    
    # ======================================
    # OPEN FILE
    # ======================================

    elif user_message.startswith("open "):

        command = user_message.replace("open ", "", 1).strip()

        extension = None
        search_name = command

        if command.startswith("pdf "):
            extension = ".pdf"
            search_name = command.replace("pdf ", "", 1).strip()

        elif command.startswith("docx "):
            extension = ".docx"
            search_name = command.replace("docx ", "", 1).strip()

        elif command in ["python file", "python files"]:
            extension = ".py"
            search_name = ""

        elif command in ["html file", "html files"]:
            extension = ".html"
            search_name = ""

        if search_name or extension:
            response = open_file(search_name, extension)
        else:
            response = "Please specify which file you want to open."

    # ======================================
    # WIKIPEDIA SEARCH
    # ======================================

    elif "search" in user_message or "wikipedia" in user_message:

        try:
            topic = user_message.replace(
                "search", ""
            ).replace("wikipedia", "").strip()

            if topic == "":
                response = "Please enter a topic to search."

            else:
                search_results = wikipedia.search(topic)

                if search_results:
                    summary = wikipedia.summary(
                        search_results[0],
                        sentences=3,
                        auto_suggest=False
                    )

                    response = summary

                else:
                    response = "No Wikipedia results found."

        except wikipedia.exceptions.DisambiguationError:
            response = (
                "Multiple results found. "
                "Please enter a more specific topic."
            )

        except wikipedia.exceptions.PageError:
            response = "Sorry, no Wikipedia page found."

        except Exception as e:
            response = "Error: " + str(e)

    
    # ======================================
    # HELP & COMMAND CENTER
    # ======================================

    elif "help" in user_message:

        response = (
            "WELCOME TO MY VIRTUAL ASSISTANT!\n\n"

            "1. GENERAL COMMANDS\n"
            "   Hello / Hi\n"
            "   How are you?\n"
            "   What is your name?\n\n"

            "2. DATE & TIME\n"
            "   What is the time?\n"
            "   What is today's date?\n\n"

            "3. WEATHER\n"
            "   Weather in Hyderabad\n"
            "   Weather in Mumbai\n\n"

            "4. NEWS\n"
            "   Latest news\n"
            "   Technology news\n"
            "   Sports news\n"
            "   Business news\n"
            "   Science news\n\n"

            "5. WIKIPEDIA\n"
            "   Search Python programming language\n"
            "   Wikipedia Artificial Intelligence\n\n"

            "6. REMINDERS & ALARMS\n"
            "   Remind me to study Python in 1 minute\n"
            "   Set alarm for 06:30 PM\n\n"

            "7. VOLUME CONTROL\n"
            "   Increase volume\n"
            "   Decrease volume\n"
            "   Mute volume\n"
            "   Unmute volume\n"
            "   Set volume to 50\n\n"

            "8. FILE MANAGEMENT\n"
            "   Search for resume\n"
            "   Search for notes\n"
            "   Find file notes.txt\n"
            "   Open resume\n"
            "   Open notes\n"
            "   Search TXT files\n"
            "   Search Python files\n"
            "   Search HTML files\n"

            "Type any command to get started!"
        )

    else:
        response = "Sorry, I don't understand that command yet. Type 'help' to see available commands."

    # ======================================
    # DISPLAY ASSISTANT RESPONSE
    # ======================================

    chat_area.insert(
        "end",
        "Assistant: " + response + "\n\n"
    )

    chat_area.config(state="disabled")

    command_entry.delete(0, "end")

    chat_area.see("end")


# ==========================================
# SEND BUTTON
# ==========================================

send_button = tk.Button(
    input_frame,
    text="Send",
    font=("Arial", 11, "bold"),
    bg="#4CAF50",
    fg="white",
    command=send_message
)
send_button.pack(side="left", padx=5)


# ==========================================
# ENTER KEY FUNCTIONALITY
# ==========================================

command_entry.bind(
    "<Return>",
    lambda event: send_message()
)


# ==========================================
# RUN APPLICATION
# ==========================================

root.mainloop()
