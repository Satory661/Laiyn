# Laiyn

An open-source personal AI assistant designed to help people
organize their lives, learn, work, and achieve long-term goals.

## Features

- Natural language interaction through Telegram
- Persistent memory and conversation history
- Task and note management
- One-time and recurring reminders
- Personal calendar with conflict detection
- Customizable AI personality
- Local SQLite storage

## Architecture

Laiyn is built with Python, Aiogram, SQLite, and Groq.

The language model interprets user requests, while Python
executes actions and manages persistent data.

## Self-hosting

Requirements:

- Python 3.12
- Telegram bot token from BotFather
- Your Telegram user ID
- Groq API key

Clone the repository:

    git clone https://github.com/Satory661/Laiyn.git
    cd Laiyn

Create a virtual environment:

    python3 -m venv .venv
    source .venv/bin/activate

Install dependencies:

    pip install -r requirements.txt

Configure the application:

    cp .env.example .env

Fill in your credentials and preferences in .env.

Start Laiyn:

    python main.py

The database is created automatically.

## Privacy

Personal data is stored in a local SQLite database.
Messages sent to the language model are processed by Groq.

Sending conversation history and persistent memory to the
model is disabled by default for new installations.
Local conversation history is still stored.

Never commit credentials or personal databases.

## Development

Run local tests:

    python -m unittest discover -s tests -v

## Roadmap

- Multi-user support
- Personal profiles and onboarding
- Habit tracking
- Long-term goal management
- Automated daily planning
- Proactive assistance
- Progress analysis
- Data export and deletion

## Project Status

Early development. The current version supports a single owner.
Public multi-user Telegram access is not implemented yet.
