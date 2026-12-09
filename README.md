# InterviewMate: AI Mock Interviewer

![Tests](https://github.com/merajularsh/interviewmate/actions/workflows/tests.yml/badge.svg)

Practise technical and HR interviews with an AI that **adapts to your answers**, then get an honest score and clear feedback.

Built for students and freshers preparing for campus placements, with **Python, Django and the Claude API**.

### 🔗 Live demo: **[interviewmate-murex.vercel.app](https://interviewmate-murex.vercel.app)**

![Dashboard](docs/screenshots/dashboard.png)

---

## Features

- **Accounts:** sign up, log in and log out with email and password. Every interview is saved to your own account.
- **8 interview tracks:** Python Developer, Java Developer, C / C++, JavaScript / Frontend, Web Developer (Django/React), Data Analyst, SQL & Databases, HR / Behavioral.
- **2 levels:** Fresher or 1-2 years. **2 lengths:** 5 or 10 questions.
- **3 question kinds**, like real placement rounds:
  - **Theory:** "What is a decorator?"
  - **Predict the output:** a code snippet, "what does this print, and why?"
  - **Write code:** "Write a function that…" or "Write a SQL query that…"
- **3 question styles:** Mixed (theory + code), Theory only, or Coding focus. HR is always theory.
- **Code-friendly answer box:** monospace font, Tab adds 4 spaces, and Enter keeps your indentation.
- **No repeats:** the AI sees the last 20 questions you were asked in earlier interviews of the same track, and is told not to repeat them.
- **Adaptive questions:** one question at a time, like a real interviewer.
  - Weak answer (0-4) → a simpler follow-up on the same topic
  - OK answer (5-7) → a new topic at the same difficulty
  - Strong answer (8-10) → a harder or deeper question
- **Practise a weak topic:** every weak topic on the dashboard and in reports has a **Practise** button that starts an interview focused only on that topic. You can also type any focus topic yourself (e.g. "SQL joins").
- **Detailed report:** overall score out of 10, a score for every answer, what was good, what was missing, what a strong answer would include, strengths, things to improve, and weak topics.
- **Dashboard:** your stats, a chart of scores over time, and your most common weak topics across all interviews.
- **Cost protection:** 5 interviews per user per day, a site-wide cap of 50 per day, a 3,000-character answer limit, small `max_tokens` and a cheap, fast model.
- **Free test mode:** `FAKE_AI=True` runs the whole app with a built-in question bank and makes no API calls.

| Start screen | Answering a question |
|---|---|
| ![Home](docs/screenshots/home.png) | ![Interview](docs/screenshots/interview.png) |

---

## Tech stack

| Part | Tool |
|---|---|
| Backend | Python 3.10+, Django 5.2 (LTS) |
| AI | Anthropic Claude API (`claude-haiku-4-5` by default), using forced tool use for structured JSON |
| Database | SQLite locally, PostgreSQL (Neon) in production via `DATABASE_URL` |
| Frontend | Django templates, plain CSS, Chart.js (served locally, no CDN) |
| Static files | WhiteNoise |
| Tests | Django test runner, with 44 tests including a mocked Claude client, run on every PR by GitHub Actions against PostgreSQL |

---

## How it works

```
Browser ──> Django views ──> ai.py ──> Claude API  (or fake_ai.py when FAKE_AI=True)
                 │
                 └──> Database: User ─< Interview ─< Turn
```

**Data model**

- `User`: a custom user model that logs in with email (no username).
- `Interview`: role, level, style, focus topic, number of questions, status, overall score, summary, strengths, improvements and weak topics (JSON lists).
- `Turn`: one question and its answer: kind (theory/output/coding), question, code snippet, topic, difficulty, answer, score, good points, missing points and the ideal answer.

**AI calls per interview** (only `N + 1` calls for `N` questions):

1. `first_question()`: writes question 1.
2. `evaluate_and_next()`: **one call** that scores the answer *and* writes the next adapted question. Combining them halves the number of API calls.
3. `final_report()`: summary, strengths, improvements and weak topics.

**Reliable JSON:** each call gives Claude a tool with a JSON schema and forces it to use that tool (`tool_choice`). The reply is always structured data, so there's no fragile text parsing. Values are still validated: scores are clamped to 0-10, and unknown difficulties fall back to "medium".

**Question kinds are planned by code, not by the AI.** `Interview.planned_kind()` decides whether question N is theory, output or coding (for example Mixed = theory, output, theory, coding, …). The AI only writes the question. This keeps every interview balanced and makes the behaviour testable.

**Code answers are reviewed, not executed.** Claude reads the code and judges correctness, logic and edge cases, ignoring tiny syntax slips. Running users' code on the server would be a security risk, so it would need a separate sandbox (see the roadmap).

**The overall score** is calculated in Python as the average of the per-answer scores. It isn't invented by the AI, so it's consistent and explainable.

**Safety and robustness**

- The user's answer is wrapped in `<answer>` tags, and the model is told to treat it only as an answer, never as instructions. This is basic prompt-injection protection.
- If an AI call fails, the user sees a friendly message and **their answer stays in the box**. If the final report fails, a "Get my report" button lets them retry.
- Double-click protection: an answer is only saved if the question is still unanswered, and a unique constraint stops duplicate questions.
- Users can only open their own interviews (other users get a 404).
- Secrets come from environment variables only.

---

## Run it locally (macOS / Linux)

```bash
git clone https://github.com/merajularsh/interviewmate.git
cd interviewmate
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # FAKE_AI=True by default, so no API key is needed
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000 and sign up.

To use the real AI, set these in `.env`:

```
FAKE_AI=False
ANTHROPIC_API_KEY=your-key-here
```

> 💡 Set a low monthly spend limit in the Anthropic Console before using a real key.

### Environment variables

| Name | Default | What it does |
|---|---|---|
| `SECRET_KEY` | none (required when `DEBUG=False`) | Django secret key |
| `DEBUG` | `False` | Debug mode. Use `True` only on your laptop |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated host names |
| `CSRF_TRUSTED_ORIGINS` | empty | e.g. `https://your-app.vercel.app` |
| `DATABASE_URL` | SQLite file | Postgres URL in production |
| `FAKE_AI` | `True` | `True` = free fake AI, `False` = real Claude |
| `ANTHROPIC_API_KEY` | empty | Your Anthropic key |
| `ANTHROPIC_MODEL` | `claude-haiku-4-5-20251001` | Which Claude model to use |
| `DAILY_INTERVIEW_LIMIT` | `5` | Interviews per user per day |
| `SITE_DAILY_INTERVIEW_LIMIT` | `50` | Interviews per day for all users together (cost safety cap) |

### Run the tests

```bash
python manage.py test
```

The tests never call the real API. The Claude code path is tested with a mocked client.

---

## Deploying (Vercel + Neon Postgres)

- Vercel detects Django from `manage.py` and runs `config/wsgi.py` as one serverless function (`vercel.json` allows 60 s for slow AI replies).
- `collectstatic` runs automatically on Vercel. `build.py` runs `migrate` on **production** deploys, so the live database is always up to date.
- The app automatically trusts its own Vercel web addresses (`VERCEL_URL` and similar), so `ALLOWED_HOSTS` and CSRF work without extra setup.
- Set these in Vercel → Settings → Environment Variables: `SECRET_KEY`, `DEBUG=False`, `FAKE_AI=False`, `ANTHROPIC_API_KEY`. `DATABASE_URL` is added by the Neon integration.
- Dependencies are listed in both `requirements.txt` (local) and `pyproject.toml` (Vercel). Keep them the same.

## Project structure

```
config/        Django settings and main URLs
accounts/      Custom email user model, sign-up form and views
core/          Home page and dashboard
interviews/    Models, views, AI service, fake AI, limits and stats
  ai.py        All Claude API calls (prompts and JSON schemas)
  fake_ai.py   Free offline AI for testing
  stats.py     Dashboard numbers and weak-topic counts
templates/     HTML templates
static/        CSS and Chart.js
```

---

## Roadmap (version 2)

- 🎤 Answer by voice (speech-to-text)
- 📄 Upload a resume so the AI asks about your own projects
- ⏱️ An answer timer, like a real interview
- ▶️ Run code answers against test cases in a secure sandbox

---

## Author

**Merajul Arsh**, B.E. Computer Science · [GitHub](https://github.com/merajularsh)

Also built: [DevMate](https://devmate-gamma.vercel.app), an AI code reviewer (Next.js + Claude API).
