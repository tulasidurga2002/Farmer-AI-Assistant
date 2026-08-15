# 🌾 Farmer AI Assistant

An AI-powered web application designed to support farmers with intelligent assistance for crop selection, weather information, crop disease detection, market information, and government agricultural schemes.

## 🚀 Features

- 🤖 **AI Chat Assistant** – Ask agriculture-related questions and get AI-powered responses.
- 🌤️ **Weather Information** – Check current weather conditions for a location.
- 🌱 **Crop Recommendation** – Get crop suggestions based on soil type, location, and season.
- 🐛 **Disease Detection** – Identify possible crop diseases from crop symptoms.
- 💰 **Market Prices** – Get brief market-related information for selected crops and locations.
- 📢 **Government Schemes** – Get information about agricultural government schemes.
- 🔐 **User Authentication** – Login and signup functionality.
- 📊 **Farmer Dashboard** – Central dashboard for accessing all farming assistance features.
- 📱 **Responsive UI** – Clean and user-friendly interface.

## 🛠️ Technologies Used

### Frontend
- HTML5
- CSS3
- JavaScript

### Backend
- Python
- Flask
- SQLite

### AI & APIs
- Google Gemini API
- Open-Meteo Weather API

### Python Libraries
- Flask
- Requests
- python-dotenv
- google-genai

## 📁 Project Structure

```text
Farmer-AI-Assistant/
│
├── app.py
├── database.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── database/
│   └── farmer_ai.db
│
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── signup.html
│   ├── forgot_password.html
│   ├── dashboard.html
│   ├── chatbot.html
│   ├── weather.html
│   ├── crop.html
│   ├── disease.html
│   ├── market.html
│   └── schemes.html
│
└── static/
    ├── css/
    │   ├── style.css
    │   ├── login.css
    │   ├── signup.css
    │   ├── dashboard.css
    │   ├── chatbot.css
    │   ├── weather.css
    │   ├── crop.css
    │   ├── disease.css
    │   ├── market.css
    │   └── schemes.css
    │
    └── js/
        └── chatbot.js