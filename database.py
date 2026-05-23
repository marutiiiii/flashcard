import sqlite3
import os
from datetime import datetime

DATABASE_PATH = 'flashcards.db'

def get_db_connection():
    """Establishes and returns a database connection with Row factory configured."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database, creating the schema and inserting seed data if empty."""
    create_table_query = """
    CREATE TABLE IF NOT EXISTS flashcards (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        front TEXT NOT NULL,
        back TEXT NOT NULL,
        category TEXT DEFAULT 'General',
        difficulty TEXT DEFAULT 'Medium',
        success_count INTEGER DEFAULT 0,
        fail_count INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_reviewed TIMESTAMP DEFAULT NULL
    );
    """
    
    with get_db_connection() as conn:
        conn.execute(create_table_query)
        conn.commit()
        
        # Check if the database has any flashcards; if empty, insert seed data
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM flashcards")
        count = cursor.fetchone()[0]
        
        if count == 0:
            seed_data = [
                (
                    "What does HTML stand for?",
                    "HyperText Markup Language - The standard markup language for documents designed to be displayed in a web browser, defining structure and content.",
                    "Web Dev",
                    "Easy"
                ),
                (
                    "Explain the difference between '==' and '===' in JavaScript.",
                    "'==' (loose equality) compares two values for equality after performing type coercion (converting types if they are different). '===' (strict equality) compares both the value and the type, returning false if types differ.",
                    "JavaScript",
                    "Medium"
                ),
                (
                    "What is the time complexity of searching in a Balanced Binary Search Tree (BST)?",
                    "O(log n) - In a balanced BST, each step of the search narrows the search space by half, resulting in logarithmic time complexity in relation to the number of nodes (n).",
                    "Computer Science",
                    "Hard"
                ),
                (
                    "What is Flask in Python?",
                    "Flask is a lightweight WSGI web application framework written in Python. It is classified as a 'microframework' because it does not require particular tools or libraries, keeping the core simple yet highly extensible.",
                    "Python",
                    "Easy"
                ),
                (
                    "What is the primary function of the 'git merge' command?",
                    "It integrates independent lines of development (branches) created by 'git branch' into a single branch, combining histories and reconciling any divergent changes.",
                    "Git",
                    "Easy"
                ),
                (
                    "What is a closure in JavaScript?",
                    "A closure is the combination of a function bundled together (enclosed) with references to its surrounding state (the lexical environment). In other words, a closure gives an inner function access to the outer function's scope even after the outer function has returned.",
                    "JavaScript",
                    "Hard"
                ),
                (
                    "What is the difference between SQL and NoSQL databases?",
                    "SQL databases are relational, table-based, use structured query language, and have predefined schemas (great for complex queries and transaction safety). NoSQL databases are non-relational, document/key-value/graph-based, have dynamic schemas, and scale horizontally (great for unstructured data and rapid development).",
                    "Databases",
                    "Medium"
                )
            ]
            
            conn.executemany(
                "INSERT INTO flashcards (front, back, category, difficulty) VALUES (?, ?, ?, ?)",
                seed_data
            )
            conn.commit()
            print("Database initialized with standard seed cards.")

def get_all_cards(search_query=None, category=None, difficulty=None):
    """Retrieves all flashcards from the database, filtering by query, category, or difficulty if provided."""
    query = "SELECT * FROM flashcards WHERE 1=1"
    params = []
    
    if search_query:
        query += " AND (front LIKE ? OR back LIKE ? OR category LIKE ?)"
        like_pattern = f"%{search_query}%"
        params.extend([like_pattern, like_pattern, like_pattern])
        
    if category:
        query += " AND category = ?"
        params.append(category)
        
    if difficulty:
        query += " AND difficulty = ?"
        params.append(difficulty)
        
    query += " ORDER BY created_at DESC"
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]

def get_card(card_id):
    """Retrieves a single card by its ID."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM flashcards WHERE id = ?", (card_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

def add_card(front, back, category, difficulty):
    """Inserts a new flashcard into the database."""
    # Default category if empty
    if not category or not category.strip():
        category = 'General'
    else:
        category = category.strip()
        
    # Default difficulty if empty
    if not difficulty or difficulty not in ['Easy', 'Medium', 'Hard']:
        difficulty = 'Medium'
        
    query = "INSERT INTO flashcards (front, back, category, difficulty) VALUES (?, ?, ?, ?)"
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, (front.strip(), back.strip(), category, difficulty))
        conn.commit()
        return cursor.lastrowid

def update_card(card_id, front, back, category, difficulty):
    """Updates an existing flashcard in the database."""
    if not category or not category.strip():
        category = 'General'
    else:
        category = category.strip()
        
    if not difficulty or difficulty not in ['Easy', 'Medium', 'Hard']:
        difficulty = 'Medium'
        
    query = """
    UPDATE flashcards 
    SET front = ?, back = ?, category = ?, difficulty = ? 
    WHERE id = ?
    """
    with get_db_connection() as conn:
        conn.execute(query, (front.strip(), back.strip(), category, difficulty, card_id))
        conn.commit()

def delete_card(card_id):
    """Deletes a flashcard by its ID."""
    with get_db_connection() as conn:
        conn.execute("DELETE FROM flashcards WHERE id = ?", (card_id,))
        conn.commit()

def get_categories():
    """Retrieves a list of all unique categories in the database."""
    query = "SELECT DISTINCT category FROM flashcards ORDER BY category ASC"
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query)
        return [row['category'] for row in cursor.fetchall()]

def update_stats(card_id, success):
    """Increments the success_count or fail_count and updates last_reviewed timestamp."""
    timestamp = datetime.now().isoformat()
    if success:
        query = "UPDATE flashcards SET success_count = success_count + 1, last_reviewed = ? WHERE id = ?"
    else:
        query = "UPDATE flashcards SET fail_count = fail_count + 1, last_reviewed = ? WHERE id = ?"
        
    with get_db_connection() as conn:
        conn.execute(query, (timestamp, card_id))
        conn.commit()

def get_dashboard_stats():
    """Calculates summary statistics for the dashboard view."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Total Cards
        cursor.execute("SELECT COUNT(*) FROM flashcards")
        total_cards = cursor.fetchone()[0]
        
        if total_cards == 0:
            return {
                'total_cards': 0,
                'total_reviews': 0,
                'overall_success_rate': 0,
                'easy_count': 0,
                'medium_count': 0,
                'hard_count': 0,
                'categories': {}
            }
            
        # Total Reviews and Success Count
        cursor.execute("SELECT SUM(success_count), SUM(fail_count) FROM flashcards")
        row = cursor.fetchone()
        successes = row[0] if row[0] is not None else 0
        fails = row[1] if row[1] is not None else 0
        total_reviews = successes + fails
        
        success_rate = round((successes / total_reviews) * 100, 1) if total_reviews > 0 else 0
        
        # Difficulty Counts
        cursor.execute("SELECT difficulty, COUNT(*) FROM flashcards GROUP BY difficulty")
        diff_rows = cursor.fetchall()
        difficulty_counts = {'Easy': 0, 'Medium': 0, 'Hard': 0}
        for d_row in diff_rows:
            difficulty_counts[d_row[0]] = d_row[1]
            
        # Category Counts
        cursor.execute("SELECT category, COUNT(*) FROM flashcards GROUP BY category ORDER BY COUNT(*) DESC")
        cat_rows = cursor.fetchall()
        category_counts = {c_row[0]: c_row[1] for c_row in cat_rows}
        
        return {
            'total_cards': total_cards,
            'total_reviews': total_reviews,
            'overall_success_rate': success_rate,
            'easy_count': difficulty_counts['Easy'],
            'medium_count': difficulty_counts['Medium'],
            'hard_count': difficulty_counts['Hard'],
            'categories': category_counts
        }
