from flask import Flask, render_template, request, jsonify
import requests
import re

app = Flask(__name__)

# API Configuration
OPENWEATHER_API_KEY = "b24c4e1be849d39d068e983ac74bbdbb"

def extract_city_name(message):
    # Remove common weather-related words and split into words
    message = message.lower().strip()
    
    # Remove common weather-related phrases
    patterns = [
        r'weather\s*(?:in|at|for)?\s*',
        r'temperature\s*(?:in|at|for)?\s*',
        r'temp\s*(?:in|at|for)?\s*',
        r'what\'?s?\s+(?:the\s+)?(?:weather|temperature|temp)\s*(?:in|at|for|of)?\s*',
        r'how\s+is\s+the\s+(?:weather|temperature|temp)\s*(?:in|at|for)?\s*',
        r'[^\w\s]'  # Remove punctuation
    ]
    
    for pattern in patterns:
        message = re.sub(pattern, ' ', message)
    
    # Remove extra spaces and return the cleaned city name
    city = ' '.join(word for word in message.split() if len(word) > 1)
    return city if city else None

def get_weather(city):
    try:
        # Get coordinates
        geo_url = f"http://api.openweathermap.org/geo/1.0/direct?q={city}&limit=1&appid={OPENWEATHER_API_KEY}"
        geo_data = requests.get(geo_url).json()
        
        if not geo_data:
            return None
            
        lat, lon = geo_data[0]['lat'], geo_data[0]['lon']

        # Get weather data
        weather_url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={OPENWEATHER_API_KEY}&units=metric"
        weather_data = requests.get(weather_url).json()

        return {
            'city': geo_data[0]['name'],
            'country': geo_data[0].get('country', ''),
            'temp': weather_data['main']['temp'],
            'feels_like': weather_data['main']['feels_like'],
            'description': weather_data['weather'][0]['description'],
            'wind_speed': weather_data['wind']['speed'],
            'humidity': weather_data['main']['humidity']
        }
    except Exception as e:
        print(f"Error getting weather data: {str(e)}")
        return None

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message', '').strip()
    
    # Try to extract city name from the message
    city = extract_city_name(user_message)
    
    if city:
        weather_data = get_weather(city)
        if weather_data:
            response = f"""
            {weather_data['city']}, {weather_data['country']}
            {weather_data['temp']}°C (Feels like {weather_data['feels_like']}°C)
            {weather_data['description'].title()}
            Wind: {weather_data['wind_speed']} m/s
            Humidity: {weather_data['humidity']}%
            """
            return jsonify({'response': response})
        else:
            return jsonify({'response': f"Sorry, I couldn't find weather data for {city}."})
    
    # Default response for non-weather queries
    responses = [
        "I'm a weather bot! Ask me about the weather in any city.",
        "Try asking something like 'What's the weather in London?', 'Temperature in New York', or just type a city name.",
        "I can tell you about temperature, humidity, and wind conditions!"
    ]
    return jsonify({'response': responses[len(user_message) % len(responses)]})

@app.route('/test')
def test():
    return "Flask is working!"

if __name__ == '__main__':
    app.run(debug=False)
