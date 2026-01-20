# Slopmaxxer 🔥

**LinkedIn Profile Analyzer for AI Content, Pretentiousness, and Slopmaxxing Detection**

Slopmaxxer scrapes and analyzes real LinkedIn profiles to detect:
- 🤖 **AI-generated content** - How much of their content was likely written by ChatGPT
- 🎭 **Pretentiousness** - Use of anecdotes to assert methods, beliefs, or "thought leadership"
- 🎯 **Truthfulness** - Likelihood of overhyping or being over-enthusiastic for job opportunities
- 📈 **Slopmaxxing Level** - LinkedIn cringe optimization score
- 💕 **Congratulation Index** - Unnecessary thanking and congratulating behavior

Plus generates **sarcastic comedy roasts** of the analyzed profiles!

## Architecture

```
┌─────────────────┐     ┌─────────────────┐
│                 │     │                 │
│  React Frontend │────▶│  FastAPI Backend│
│  (Vite + TS)    │     │  (Python)       │
│                 │     │                 │
└─────────────────┘     └────────┬────────┘
                                 │
                    ┌────────────┴────────────┐
                    │                         │
              ┌─────▼─────┐           ┌───────▼───────┐
              │           │           │               │
              │ LinkedIn  │           │   Analyzer    │
              │ Scraper   │           │ (Copilot CLI) │
              │(Playwright)│           │               │
              └───────────┘           └───────────────┘
```

## Features

- **Real LinkedIn Scraping**: Uses Playwright for real-time profile data
- **Session Management**: Login once, reuse session for multiple analyses
- **Modern Chat UI**: AI chatbot-style interface for analyzing profiles
- **Multi-factor Analysis**: Combines rule-based linguistic analysis with LLM insights
- **Academic-inspired AI Detection**: Uses patterns from research on AI-generated text detection
- **Comedy Roasts**: Generates witty, sarcastic commentary on profiles
- **No API Keys Required**: Uses GitHub Copilot CLI for LLM analysis (included with GitHub Copilot subscription)

## Setup

### Prerequisites

- Python 3.11+
- Node.js 18+
- **GitHub Copilot CLI** (installed and authenticated via `gh auth login`)

### Installing Copilot CLI

```bash
# Install via Homebrew (macOS)
brew install github/gh-copilot/copilot-cli

# Or via npm
npm install -g @github/copilot-cli

# Authenticate with GitHub
gh auth login
```

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Run the server
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

The frontend will be available at http://localhost:3000

## Usage

1. Start the backend server (runs on port 8000)
2. Start the frontend development server (runs on port 3000)
3. **Click "Login to LinkedIn"** - This opens a browser for you to log in
4. Once logged in, enter any LinkedIn username to analyze
5. View the analysis results and enjoy the roast!

### LinkedIn Authentication

The scraper requires LinkedIn authentication. When you click "Login to LinkedIn":

1. A browser window will open to LinkedIn's login page
2. Log in with your LinkedIn credentials
3. Complete any security checks (2FA, CAPTCHA, etc.)
4. The session will be saved for future use

Your session is stored locally in `backend/sessions/linkedin_session.json`.

## API Endpoints

### Session Management

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/session/status` | GET | Check if a LinkedIn session exists |
| `/session/create` | POST | Open browser for manual LinkedIn login |
| `/session/login` | POST | Login with email/password (may trigger security checks) |
| `/session` | DELETE | Delete the current session |

### Analysis

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/analyze` | POST | Analyze a LinkedIn profile |
| `/health` | GET | Health check |

### Example Request

```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"username": "williamhgates"}'
```

## AI Detection Methodology

The AI detection uses a hybrid approach:

1. **Linguistic Pattern Analysis** (Rule-based)
   - Filler phrases ("in today's", "it's important to")
   - Hedging words ("essentially", "fundamentally")
   - Transition overuse ("furthermore", "moreover")
   - Verbose patterns ("in order to", "due to the fact that")

2. **LLM Analysis** (GPT-4o)
   - Contextual understanding of writing style
   - Detection of templated vs. authentic content
   - Analysis of personal voice and specificity

The final score is a weighted combination: 40% linguistic + 60% LLM.

## Pretentiousness Detection

Detects:
- Buzzword usage (synergy, leverage, paradigm, etc.)
- Humble-brag patterns ("I'm often told", "people always ask me")
- Anecdotal assertions ("Years ago I learned...")
- Excessive use of emojis and hashtags

## Project Structure

```
slopmaxxer/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py          # FastAPI app with session endpoints
│   │   ├── scraper.py       # LinkedIn scraper (Playwright-based)
│   │   └── analyzer.py      # Content analyzer
│   ├── sessions/            # Stored LinkedIn sessions
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── App.tsx          # Main React component
│   │   ├── api.ts           # API client with session management
│   │   ├── types.ts         # TypeScript types
│   │   ├── main.tsx         # Entry point
│   │   └── index.css        # Styles
│   ├── package.json
│   └── vite.config.ts
├── start-backend.sh
├── start-frontend.sh
├── instructions.txt
└── README.md
```

## Best Practices

1. **Rate Limiting** - Don't scrape too many profiles in quick succession
2. **Session Reuse** - The session is saved automatically for future use
3. **Respect LinkedIn ToS** - Use responsibly and for educational purposes

## Troubleshooting

### "No LinkedIn session found"
Click the "Login to LinkedIn" button in the header to authenticate.

### "Session expired"
Your LinkedIn session has expired. Click "Logout" then "Login to LinkedIn" again.

### "Rate limited by LinkedIn"
Wait a few minutes before trying again. LinkedIn limits scraping requests.

### "Profile not found"
The profile may be private or the username may be incorrect.

## License

MIT - Use responsibly and for entertainment purposes only!

## Disclaimer

This tool is for educational purposes only. Make sure to comply with LinkedIn's Terms of Service and use responsibly. The authors are not responsible for any misuse of this tool.
