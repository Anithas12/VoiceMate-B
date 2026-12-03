
## 📌 Overview

**VoiceMate** is a full-stack conversational AI assistant designed to bridge the gap between text-based chatbots and natural voice interaction. Unlike standard assistants that only return text, VoiceMate completes the full voice loop—allowing users to speak or type prompts and receive responses as both **readable text** and **playable audio**.

Built with a focus on security and stateful conversations, the platform includes:
* **Context-Aware Memory:** Persists chat history per user, enabling seamless multi-turn conversations that retain recent context across sessions.
* **End-to-End Architecture:** Combines JWT authentication, relational database modeling, RESTful API design, third-party AI integration, and defensive error handling.

## 🎯 Objectives
* Accept user input as voice (an uploaded recording) or text.
* Reply in text and audio.
* Show and store the full conversation history for each user.
* Keep every user's chats private using JWT authentication.
* Never crash. Every failure is caught and returned as a clear, friendly message.


## ✨ Features

* User registration and login with JWT authentication (access and refresh tokens).
* Private conversation management (create, view, rename and delete).
* AI-powered text chat with the last 20 messages as conversation context.
* Automatic speech generation with playable MP3 responses.
* Speech-to-text transcription with English and Malayalam support.
* Per-chat language selection for AI replies and voice output.
* Automatic chat title generation from the first message.
* Input validation for empty messages, audio uploads and file size limits.
* Global exception handling with structured JSON error responses.
* Django admin panel for managing users, conversations and messages.


## 🛠️ Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Language** | Python 3.12+ |
| **Backend Framework** | Django, Django REST Framework |
| **Authentication** | `djangorestframework-simplejwt` (JWT) |
| **AI Replies & Transcription** | Google Gemini API (`google-genai`) |
| **Text-to-Speech** | `edge-tts` (English and Malayalam voices) |
| **Database** | SQLite (development) |
| **Cross-Origin Requests** | `django-cors-headers` |
| **Configuration** | `python-dotenv` |
| **Frontend (In Progress)** | React, Vite, JavaScript |
| **Tools** | Git & GitHub, Postman, VS Code |



## 🏗️ System Architecture

```text
React.js → Django REST Framework → Gemini AI (LLM & STT) → Edge-TTS → SQLite & Audio Storage
```


## 🔄 Workflow

### 💬 Sending a Text Message
1. **Request:** Client sends the message payload to `POST /api/conversations/<id>/messages/`.
2. **Authorization:** API validates the **JWT** and verifies conversation ownership.
3. **Persistence:** User message is saved to the database.
4. **Context & Generation:** The last **20 messages** and a system prompt are sent to **Gemini AI** to generate a context-aware reply.
5. **Storage:** AI reply is persisted in the database.
6. **Speech Synthesis:** Reply text is converted to speech via **Edge-TTS** and saved as an `.mp3` file.
7. **Response:** API returns both the text messages and the playable audio URL.

### 🎙️ Sending a Voice Message
1. **Upload:** Audio recording is uploaded to `POST /api/transcribe/`.
2. **Transcription:** API transcribes the audio via **Gemini STT** and returns the text transcript.
3. **Unified Pipeline:** The transcript is forwarded through the standard text message endpoint (`POST /api/conversations/<id>/messages/`).

> 💡 **Design Note:** Voice and text share a single unified messaging pipeline, allowing users to review and edit their speech transcript before sending it.


## 📂 Project Structure

```text
voicemate-backend/
├── app/
│   ├── migrations/
│   ├── admin.py              # Admin registration
│   ├── exceptions.py         # Global error handler
│   ├── llm.py                # AI reply service (Gemini)
│   ├── models.py             # Conversation & Message models
│   ├── serializers.py        # JSON conversion and validation
│   ├── stt.py                # Speech-to-text service
│   ├── tts.py                # Text-to-speech service
│   ├── urls.py               # API routes
│   └── views.py              # API views
├── voiceassistant/           # Project settings and root URLs
├── manage.py
├── requirements.txt
├── .env.example              # Template for environment variables
└── README.md
```


## ⚙️ Installation & Setup

### Prerequisites
* **Python 3.12+**
* **Git**
* A free **Gemini API Key** from [Google AI Studio](https://google.com)

### 1. Clone & Set Up Environment
```bash
git clone https://github.com
cd VoiceMate-B

# Create and activate virtual environment
python -m venv env
env\Scripts\activate          # Windows
# source env/bin/activate     # macOS / Linux

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env` (`copy .env.example .env` on Windows or `cp .env.example .env` on macOS/Linux) and add your API key:

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.0-flash
```
> **Note:** If you encounter a `"model not found"` error, check Google AI Studio for the latest model name and update `GEMINI_MODEL`.

### 3. Migrate Database & Run Server
```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

* **API Base URL:** `http://127.0.0`
* **Admin Panel:** `http://127.0.0admin/`
* *(Requires an active internet connection for Gemini AI replies and Edge-TTS voice generation.)*


## 🧪 API Endpoints & Testing

You can test the backend using **Postman** or **cURL** (`http://127.0.0.1:8000`):

| Method | Endpoint | Description | Sample Payload |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/register/` & `/api/token/` | Register and obtain JWT access token | `{"username": "...", "password": "..."}` |
| `POST` | `/api/conversations/` | Create a new private chat session | *Bearer Token required* |
| `POST` | `/api/conversations/<id>/messages/` | Send text & receive text + `audio_file` | `{"text": "Hello"}` |
| `POST` | `/api/transcribe/` | Upload audio file to get text transcript | `form-data` (`audio` file) |

> 💡 **Token Refresh:** If your access token expires, call `POST /api/token/refresh/` with your refresh token.



## 🚀 Future Improvements

* **Interactive React Frontend:** Complete the UI with a microphone button, built-in audio player, and language switcher.
* **In-Browser Voice Recording:** Add live microphone capture directly from the web interface.
* **Conversation Summaries:** One-click button to summarize lengthy chat threads.
* **Malayalam Practice Mode:** Interactive language learning mode with gentle grammar and pronunciation feedback.
* **Analytics Dashboard:** Track total chats, message volume, and recent user activity.
* **Production Database:** Migrate from SQLite to **MySQL** or **PostgreSQL**.
* **Containerized Deployment:** Package the application with **Docker** and a production web server (Gunicorn/Nginx).
















