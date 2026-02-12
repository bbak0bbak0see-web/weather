🌤️ Weather & Wind Checker
A sleek, real-time weather dashboard built with Streamlit that provides not just the basics, but also interactive wind direction visualizations and time-based predictions.

✨ Key Features

Real-Time Data: Fetches current temperature, humidity, and atmospheric pressure using the OpenWeatherMap API.


Predictive Wind Analytics: Includes a custom algorithm to estimate wind speed and direction changes for the next 1–6 hours.


Interactive Compass: Visualizes wind direction using a dynamic Plotly compass.


Smart Clothing Suggestions: Automatically recommends outfits based on the current temperature (e.g., light clothes for 28°C+ or scarves for 10°C-).


Secure API Management: Supports both manual sidebar input and secure secrets.toml integration for API keys.

🛠️ Tech Stack

Framework: Streamlit 


API: OpenWeatherMap API 


Data & Visualization: NumPy, Plotly 


HTTP Client: Requests 

🚀 Getting Started
1. Prerequisites
Python 3.8+

An API Key from OpenWeatherMap

2. Installation
Clone the repository and install the dependencies:

Bash
git clone https://github.com/yourusername/weather-wind-checker.git
cd weather-wind-checker
pip install -r requirements.txt

Note: Ensure your requirements.txt includes streamlit, requests, numpy, and plotly.
+1

3. Configuration
You can handle your API key in two ways:

Option A: Enter it directly in the app's sidebar when running.


Option B: Create a .streamlit/secrets.toml file (which is already ignored by your .gitignore ) and add:

Ini, TOML
WEATHER_API_KEY = "your_actual_api_key_here"
4. Run the App
Bash
streamlit run app.py
📂 Project Structure

app.py: The core application logic and UI.


.gitignore: Prevents sensitive info (like secrets) and environment files from being uploaded.


requirements.txt: List of necessary Python packages.
