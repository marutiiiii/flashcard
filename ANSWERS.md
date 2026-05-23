# ANSWERS.md — Technical Assessment: Persistent Mini-App

---

## 1. How to run

On a fresh machine, follow these steps:

**Prerequisites:** Python 3.8 or higher must be installed.

```bash
# 1. Clone / copy the project and navigate into it
cd flashcard-app

# 2. Create and activate a virtual environment
python -m venv venv

# Windows:
venv\Scripts\activate

# macOS / Linux:
source venv/bin/activate

# 3. Install the single dependency (Flask)
pip install -r requirements.txt

# 4. Start the server
python app.py
```

Then open **http://127.0.0.1:5000** in your browser. That is the entire setup — no database configuration, no migrations, no environment variables required. The SQLite database (`flashcards.db`) is automatically created and seeded with sample cards on first launch.

---

## 2. Stack choice

**Stack:** Python · Flask · SQLite · Vanilla HTML/CSS/JavaScript

**Why this stack?**

- **Flask** is a micro-framework that stays out of the way. It gives you routing, templating (Jinja2), and an dev server in one `pip install`, with zero boilerplate to configure before writing real logic. For a self-contained CRUD app, it's exactly as much framework as you need — nothing more.
- **SQLite** needs no server process, no credentials, and no Docker. The entire database is a single file (`flashcards.db`) that lives in the project root and survives restarts automatically. That "persistent between runs" requirement is literally the file sitting on disk.
- **Vanilla JS / CSS** — no build step, no bundler, no `node_modules`. Every browser can run the quiz engine and 3D card flip animations with zero dependencies outside of Python.

**What would have been a worse choice and why?**

Using a full React + Node.js + PostgreSQL stack would have introduced a multi-service setup (separate API server, database server, frontend dev server), a build pipeline, and dozens of transitive dependencies — all for a CRUD app a single person uses. It would have made the "run on a fresh machine" experience painful and fragile. Django would also be overkill: its ORM, admin scaffolding, migrations system, and settings module exist to solve problems this app doesn't have.

---

## 3. One real edge case

**Edge case: empty category field submitted from the form.**

Handled in: [`database.py`, line 127–130](database.py)

```python
# database.py  — add_card() function, lines 127-130
if not category or not category.strip():
    category = 'General'
else:
    category = category.strip()
```

If a user submits the "Add Card" form while leaving the Category field blank, the raw form value is an empty string `""`. Without this guard, the card would be stored with `category = ""` (an empty string), which is different from `NULL` and different from `'General'`. That would cause it to silently appear in no filter group on the dashboard, and the category dropdown would grow a blank entry. The guard normalises all blank / whitespace-only submissions to the default value `'General'` before the SQL `INSERT` runs. The same guard is replicated in `update_card()` at line 145–148 so editing a card cannot reintroduce the problem.

---

## 4. AI usage

I used **Antigravity (Google DeepMind's AI coding assistant)** throughout the build.

**Specific interactions and what I changed:**

1. **Quiz shuffle algorithm prompt:** I asked: *"Give me a JS Fisher-Yates shuffle for an array of card objects."* The AI returned a clean one-liner using `Math.random()`. I kept it as-is — it was correct and idiomatic.

2. **3D flip CSS prompt:** I asked: *"Write CSS for a realistic 3D card flip on hover using `transform-style: preserve-3d`."* The AI generated the keyframe structure. I changed the `transition` duration from `0.3s` to `0.5s` and added `backface-visibility: hidden` to both `.card-front` and `.card-back` because the initial output had a brief flash of the back face during the flip.

3. **`get_dashboard_stats()` function:** I asked the AI to write the aggregation SQL. It returned a single complex query using multiple `LEFT JOIN`s. I replaced it with multiple simple `cursor.execute()` calls instead, because the joined version was harder to read and the performance difference is negligible for this scale.

4. **AJAX review endpoint:** I asked: *"Write a Flask route that receives a JSON POST body with a `success` boolean and updates a SQLite row."* The AI gave me the full route. I added the `or {}` fallback on `request.get_json()` (line 147 in `app.py`) myself, because the AI version would throw a `TypeError` if the client sent a request with no body or a wrong `Content-Type` header.

---

## 5. Honest gap

The quiz session has **no server-side persistence**. When a user completes a quiz round, the individual card results (which cards they got right/wrong in that session) are sent to the server one at a time via AJAX as they click Easy/Hard, and the `success_count`/`fail_count` columns are incremented. But if the browser tab is closed mid-session, any cards not yet rated are simply lost — there is no "resume session" or "incomplete session" record written anywhere.

The fix with another day would be to add a `sessions` table: record a session start event, write each card result immediately as the user rates it (not just a counter increment, but a `session_id` + `card_id` + `result` row), and on page load check whether an unfinished session exists and offer to resume it. That would also unlock proper per-session accuracy analytics rather than just lifetime totals.
