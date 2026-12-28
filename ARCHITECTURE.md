# Laiyn Architecture

## Technology Stack

- Python 3.12
- Aiogram — Telegram integration
- Groq — language model API
- SQLite — persistent storage
- Asyncio — asynchronous execution
- systemd — production deployment on Linux

## Project Structure

    Laiyn/
    ├── app/
    │   ├── config.py
    │   ├── database/
    │   │   ├── storage.py
    │   │   └── reminders.py
    │   ├── handlers/
    │   │   ├── commands.py
    │   │   └── chat.py
    │   ├── prompts/
    │   │   ├── system.txt
    │   │   ├── memory.txt
    │   │   └── tools.txt
    │   └── services/
    │       ├── llm.py
    │       ├── retrieval.py
    │       ├── tools.py
    │       ├── scheduler.py
    │       ├── reminder_tools.py
    │       └── calendar_tools.py
    ├── tests/
    │   └── test_storage.py
    ├── main.py
    ├── requirements.txt
    └── .env.example

## Message Processing

1. Telegram delivers a message to Aiogram.
2. A handler processes the command or conversation.
3. Relevant memory and history are retrieved if enabled.
4. Groq interprets the natural language request.
5. The tool engine validates and executes requested actions.
6. SQLite stores persistent information.
7. The result is returned to the user.

## Background Scheduler

The scheduler checks pending reminders every five seconds.
Reminder delivery does not require an LLM request.

## Privacy

Credentials and personal databases are excluded from Git.
The current implementation supports a single authorized owner.

## Current Limitations

- Single-user architecture
- External LLM API dependency
- Lexical memory retrieval
- Fixed-interval recurring reminders
- Basic automated test coverage

## Future Architecture

Laiyn will support two deployment models:

- Hosted Telegram assistant with isolated user data
- Independent self-hosted instances

Multi-user support will require user-scoped storage,
personal settings, onboarding, access control,
and per-user resource limits.
