# HintCoach

**Don't skip the thinking.** A local-first Python coding tutor that encourages students to solve problems themselves, through a four-stage hint ladder.

## Quick start (Python 3.10+)

No dependencies or API key are needed for the built-in challenges.

```bash
python app.py
```

Open http://127.0.0.1:8000. Choose a practice exercise, edit your Python attempt, describe your reasoning, and request a hint. Revise your attempt or reflection to unlock the next stage. There is no automatic solution reveal.

## Optional: AI coaching for custom problems

Set an OpenAI API key in your local shell. Never commit it to Git. An API account may incur usage charges; ChatGPT subscriptions do not include API credits.

PowerShell:
```powershell
$env:OPENAI_API_KEY = "your-key"
python app.py
```

Command Prompt:
```bat
set OPENAI_API_KEY=your-key
python app.py
```

macOS/Linux:
```bash
export OPENAI_API_KEY="your-key"
python app.py
```

Select **AI coach**, enter a Python problem, attempt and reflection, and enable the consent checkbox. The app sends these details to the OpenAI Chat Completions API, using a server-side key. Configure `OPENAI_MODEL` to a compatible model available in your account (the default is `gpt-4.1-mini`).

The app uses a staged Socratic system prompt and a limited output-format filter. Language models can still reveal more than intended; this prototype is not an assessment-security boundary. There is no code execution, grading, learner account, or persistent storage. Do not enter confidential course materials, real student records or secrets. API provider processing and retention are governed by its policies. The built-in demo never makes an AI request.

## Architecture

```text
Browser UI -> local HTTP server -> tutoring engine
                                 |-> offline challenge hints + AST syntax check
                                 |-> optional OpenAI API (only with consent)
```

1. **Identify the goal:** Understand what the problem asks.
2. **Find the approach:** Choose a useful concept or data structure.
3. **Locate the gap:** Trace or examine the attempted logic.
4. **Plan the next step:** Describe the adjustment without receiving the finished code.

The browser holds session state until refresh. The Python backend validates inputs, applies tutor instructions, and never executes submitted code. The HTTP server is for local development only; do not expose it directly to the public internet.

## Tests

```bash
python -m unittest discover -v
```

Includes offline and mocked AI cases and HTTP integration checks. The live AI mode requires your API credentials and is not exercised by the automated tests.

## Teaching uses

- Help beginners debug without giving away answers.
- Ask for a brief explanation before each hint and have students demonstrate and explain their final code independently.
- Extend `EXERCISES` in `coach.py` with new original problems and progressively specific hints.

## Project structure

- `app.py`: Local HTTP server and JSON API.
- `coach.py`: Practice exercises, static syntax observations and optional AI tutor.
- `index.html`, `style.css`, `app.js`: Responsive web interface.
- `test_coach.py`: Unit and HTTP integration tests.

MIT licensed.
