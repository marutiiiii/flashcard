# Brainwave — Persistent Flashcard App

A persistent flashcard web application built with **Python · Flask · SQLite**. Create, study, update and delete flashcards. All cards survive restarts — they are stored in a local SQLite file (`flashcards.db`).

---

## How to Run (fresh machine)

```bash
# 1. Enter the project directory
cd flashcard-app

# 2. Create a virtual environment
python -m venv venv

# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

# 3. Install dependencies (just Flask)
pip install -r requirements.txt

# 4. Start the app
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

> No database setup required — `flashcards.db` is created automatically on first run with sample cards pre-loaded.

---

## Features

| Feature | Description |
|---|---|
| **Full CRUD** | Create, view, edit and delete flashcards |
| **Persistence** | SQLite file — data survives restarts |
| **Study Quiz** | Interactive card-flip quiz with keyboard shortcuts |
| **Review Stats** | Per-card success/fail counts updated via AJAX |
| **Filtering** | Filter cards by category and difficulty |
| **Live Preview** | Real-time card preview while typing in add/edit forms |
| **Seed Data** | 7 starter cards auto-loaded on first launch |

### Keyboard shortcuts (Quiz mode)

| Key | Action |
|---|---|
| `Space` | Flip card |
| `1` or `h` | Mark Hard (incorrect) |
| `2` or `e` | Mark Easy (correct) |

---

## Project Structure

```
flashcard-app/
├── app.py           # Flask routes and API endpoints
├── database.py      # SQLite CRUD operations
├── requirements.txt # Dependencies (Flask only)
├── templates/
│   ├── base.html    # Shared layout and styles
│   ├── index.html   # Dashboard + card list
│   ├── add.html     # Add card form with live preview
│   ├── edit.html    # Edit card form with live preview
│   └── quiz.html    # Interactive study session
├── README.md
└── ANSWERS.md       # Assessment Q&A
```

---

## Database Schema

Single table: `flashcards`

| Column | Type | Notes |
|---|---|---|
| `id` | INTEGER | Primary key, auto-increment |
| `front` | TEXT | Question / prompt |
| `back` | TEXT | Answer / explanation |
| `category` | TEXT | Tag (default: `'General'`) |
| `difficulty` | TEXT | `'Easy'`, `'Medium'`, or `'Hard'` |
| `success_count` | INTEGER | Times marked correct |
| `fail_count` | INTEGER | Times marked incorrect |
| `created_at` | TIMESTAMP | Auto-set on insert |
| `last_reviewed` | TIMESTAMP | Updated on each review |

---

## Troubleshooting

- **Port 5000 in use?** → Run `python app.py` after changing `port=5000` to `port=8080` in `app.py`, or run `flask run --port=8080`
- **Icons not loading?** → The app uses Lucide Icons from CDN — requires internet connection
- **Database locked?** → Close any SQLite GUI tool that has `flashcards.db` open
