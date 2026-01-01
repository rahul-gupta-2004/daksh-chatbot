# CS Mentor AI

An animated chatbot for Christ University Computer Science Department.

## Features

- Instant answers about courses, faculty, events, placements
- Interactive robot with animations (wave, talk, loading)
- Supports multiple AI models (Gemini, Groq, GPT, Llama, Kimi)
- Uses live department data from CSV files
- User-friendly PyGame interface

## Setup

1. Install dependencies: `pip install -r requirements.txt`
2. Add API keys to `.env` file
3. Add CSV data files to `data/` folder
4. Run: `python main.py`

## API Keys Required

Create a .env file in the root directory with:

```

GOOGLE_API_KEY=your_google_gemini_api_key

GROQ_API_KEY=your_groq_api_key

HUGGINGFACE_API_KEY=your_huggingface_api_key

```

## Supported AI Models

- Google Gemini
- Groq AI
- GPT-OSS 20B
- Kimi K2 Thinking
- Meta Llama 3.1 8B

## Project Structure

- `data.py` - Loads and processes CSV data
- `chat.py` - Chatbot logic and prompts
- `models.py` - AI model integrations
- `main.py` - GUI application with animations
- `data/` - Department datasets (CSV files)
- `icons/` - UI button icons
- `*File/` folders - Robot animation frames

## Usage

- Type questions in the text box
- Click predefined buttons for common queries
- Click wave button for greetings
- Switch AI models in settings
- Press Enter to submit
