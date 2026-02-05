🌤️ Weather & Wind Forecast App
A sleek, interactive Streamlit application that provides real-time weather data and predicts wind conditions. This app uses the OpenWeatherMap API to fetch current weather, calculates wind chill, and visualizes wind direction using an intuitive compass.

✨ Features
Real-time Weather: Get live temperature, humidity, and atmospheric pressure.

Wind Prediction: Use a slider to predict wind speed and direction changes over the next 6 hours.

Interactive Compass: Visualizes wind direction using Plotly-based charts.

Clothing Recommendations: Smart suggestions based on the current temperature.

Secure API Management: Supports Streamlit Secrets for safe API key handling.

🚀 Getting Started
1. Prerequisites
Make sure you have Python installed, then install the required libraries:

Bash
pip install streamlit requests numpy plotly
2. Get your API Key
Sign up at OpenWeatherMap.

Generate your free API Key.

3. Configuration (Secret Key)
To run the app securely without typing your API key every time, create a folder named .streamlit and a file named secrets.toml inside it:

Project Structure:

Plaintext
your-project-folder/
├── .streamlit/
│   └── secrets.toml
└── app.py
Inside secrets.toml:

Ini, TOML
WEATHER_API_KEY = "YOUR_ACTUAL_API_KEY_HERE"
⚠️ Important: Add .streamlit/ to your .gitignore file to ensure your private API key is not pushed to GitHub!

4. Run the App
Bash
streamlit run app.py
🛠️ Tech Stack
Frontend: Streamlit

Data Source: OpenWeatherMap API

Visualization: Plotly

Data Processing: NumPy
