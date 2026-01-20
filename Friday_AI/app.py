from flask import Flask, render_template, request, jsonify, send_from_directory
import pyjokes
import wikipedia
import os
import psutil
import datetime
import random 
from online import find_my_ip, search_on_google, get_news, weather_forecast, send_whatsapp_message, get_random_advice, youtube
from conv import random_text

app = Flask(__name__)
USER = "Sir"
HOSTNAME = "FRIDAY"
MUSIC_DIR = os.path.join(os.path.expanduser("~"), "Music")

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/music/list')
def list_music():
    try:
        songs = [f for f in os.listdir(MUSIC_DIR) if f.endswith(('.mp3', '.wav', '.m4a'))]
        return jsonify(songs)
    except Exception as e:
        return jsonify([])

@app.route('/music/play/<filename>')
def play_music(filename):
    return send_from_directory(MUSIC_DIR, filename)

@app.route('/process_command', methods=['POST'])
def process_command():
    data = request.json
    query = data.get('query', '').lower()
    response_text = ""
    action = None
    
    if not query:
        return jsonify({'response': "I didn't hear anything.", 'action': None})

    # Logic ported from main.py
    if "how are you" in query:
        response_text = "I am absolutely fine sir. What about you?"

    elif "good bye" in query or "ok bye" in query or "stop" in query:
        response_text = "Your personal assistant FRIDAY is shutting down, Good bye"
    
    elif "time" in query:
        strTime = datetime.datetime.now().strftime("%H:%M:%S")
        response_text = f"Sir, the time is {strTime}"

    elif "open command prompt" in query:
        response_text = "Opening command prompt for you sir"
        os.system("start cmd")

    elif "open camera" in query:
        response_text = "Opening camera for you sir"
        os.system('start microsoft.windows.camera:')
        
    elif 'wikipedia' in query:
        response_text = "Searching in wikipedia..."
        query = query.replace("wikipedia", "")
        try:
            results = wikipedia.summary(query, sentences=2)
            response_text = f"According to wikipedia, {results}"
        except:
            response_text = "I couldn't find anything on Wikipedia."
            
    # --- Integration of Missing Features ---
    
    # Social Media Shortcuts (Client Side)
    elif 'facebook' in query:
        response_text = "Opening Facebook"
        action = {'type': 'open_url', 'url': 'https://www.facebook.com'}
        
    elif 'instagram' in query:
         response_text = "Opening Instagram"
         action = {'type': 'open_url', 'url': 'https://www.instagram.com'}
         
    elif 'discord' in query:
         response_text = "Opening Discord"
         action = {'type': 'open_url', 'url': 'https://discord.com'}
         
    elif 'whatsapp' in query and 'send' not in query:
         response_text = "Opening WhatsApp requests"
         action = {'type': 'open_url', 'url': 'https://web.whatsapp.com'}

    # WhatsApp Messaging (Server Side Automation)
    elif "send whatsapp message" in query:
        # This is tricky via voice without parameters. 
        # For now, we will handle a specific syntax or just prompt.
        # "send whatsapp message to +1234567890 saying hello world"
        # Parsing is fragile.
        # Alternative: Return an action to the frontend to show a form.
        response_text = "Please enter the recipient number and message in the interface."
        action = {'type': 'show_whatsapp_form'}
        
    # Local Music Player (Streaming)
    elif 'play song' in query or 'play music' in query or 'sing a song' in query:
        try:
            songs = [f for f in os.listdir(MUSIC_DIR) if f.endswith(('.mp3', '.wav', '.m4a'))]
            if songs:
                song = random.choice(songs)
                response_text = f"Playing {song}"
                action = {'type': 'play_music', 'filename': song}
            else:
                response_text = "I couldn't find any music files in your Music folder."
        except Exception as e:
            response_text = f"Error accessing music: {str(e)}"

    elif 'play' in query:
         query = query.replace('play', '').strip()
         response_text = f"Playing {query} on YouTube"
         action = {'type': 'open_url', 'url': f'https://www.youtube.com/results?search_query={query}'}
    
    elif "open youtube" in query:
        response_text = "Opening YouTube"
        action = {'type': 'open_url', 'url': 'https://www.youtube.com'}

    elif "open google" in query:
        response_text = "Opening Google"
        action = {'type': 'open_url', 'url': 'https://www.google.com'}

    elif 'joke' in query:
        joke = pyjokes.get_joke()
        response_text = joke

    elif "weather" in query:
        if "in" in query:
            city = query.split("in")[-1].strip()
            try:
                weather, temp, feels_like = weather_forecast(city)
                response_text = f"The current temperature is {temp}, but it feels like {feels_like}. The weather report describes it as {weather}."
            except:
                response_text = "I couldn't find the weather for that city."
        else:
            response_text = "Please specify the city, for example: Weather in London."

    elif "news" in query:
        headlines = get_news()
        response_text = "Here are the top headlines: " + ". ".join(headlines)

    elif 'ip address' in query:
        ip_address = find_my_ip()
        response_text = f"Your IP Address is {ip_address}"

    elif "battery" in query:
        battery = psutil.sensors_battery()
        percentage = battery.percent
        response_text = f"System has {percentage} percent battery"
        
    elif "advice" in query:
        advice = get_random_advice()
        response_text = f"Here's some advice: {advice}"

    else:
        response_text = random.choice(random_text)

    return jsonify({'response': response_text, 'action': action})

@app.route('/send_whatsapp', methods=['POST'])
def trigger_whatsapp():
    data = request.json
    number = data.get('number')
    message = data.get('message')
    
    if not number or not message:
        return jsonify({'status': 'error', 'message': 'Missing data'})
        
    try:
        # Warning: This opens browser on SERVER
        send_whatsapp_message(number, message)
        return jsonify({'status': 'success', 'message': 'WhatsApp message initiated on server.'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
