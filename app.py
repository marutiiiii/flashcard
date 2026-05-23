from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import database

app = Flask(__name__)
app.secret_key = 'super_secret_key_for_flashcards'  # For flash messaging

# Initialize the SQLite database and seed initial values if necessary
with app.app_context():
    database.init_db()

@app.route('/')
def index():
    """Dashboard homepage. Displays statistics, category lists, search and card list."""
    search_query = request.args.get('q', '').strip()
    category_filter = request.args.get('category', '').strip()
    difficulty_filter = request.args.get('difficulty', '').strip()
    
    # Clean filters if 'All' is selected
    cat_filter = None if category_filter == 'All' or not category_filter else category_filter
    diff_filter = None if difficulty_filter == 'All' or not difficulty_filter else difficulty_filter
    
    # Get filtered cards
    cards = database.get_all_cards(
        search_query=search_query if search_query else None,
        category=cat_filter,
        difficulty=diff_filter
    )
    
    stats = database.get_dashboard_stats()
    categories = database.get_categories()
    
    return render_template(
        'index.html',
        cards=cards,
        stats=stats,
        categories=categories,
        search_query=search_query,
        selected_category=category_filter or 'All',
        selected_difficulty=difficulty_filter or 'All'
    )

@app.route('/add', methods=['GET', 'POST'])
def add():
    """View to add a new flashcard with form validation."""
    if request.method == 'POST':
        front = request.form.get('front', '').strip()
        back = request.form.get('back', '').strip()
        category = request.form.get('category', '').strip()
        difficulty = request.form.get('difficulty', 'Medium').strip()
        
        if not front or not back:
            flash('Error: Both Front (Question) and Back (Answer) fields are required!', 'danger')
            categories = database.get_categories()
            return render_template('add.html', categories=categories, front=front, back=back, category=category, difficulty=difficulty)
            
        try:
            database.add_card(front, back, category, difficulty)
            flash('Success! Flashcard added successfully.', 'success')
            return redirect(url_for('index'))
        except Exception as e:
            flash(f'Database Error: {str(e)}', 'danger')
            
    categories = database.get_categories()
    return render_template('add.html', categories=categories)

@app.route('/edit/<int:card_id>', methods=['GET', 'POST'])
def edit(card_id):
    """View to edit an existing flashcard."""
    card = database.get_card(card_id)
    if not card:
        flash('Error: Flashcard not found.', 'danger')
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        front = request.form.get('front', '').strip()
        back = request.form.get('back', '').strip()
        category = request.form.get('category', '').strip()
        difficulty = request.form.get('difficulty', 'Medium').strip()
        
        if not front or not back:
            flash('Error: Both Front and Back fields are required!', 'danger')
            categories = database.get_categories()
            return render_template('edit.html', card=card, categories=categories)
            
        try:
            database.update_card(card_id, front, back, category, difficulty)
            flash('Success! Flashcard updated successfully.', 'success')
            return redirect(url_for('index'))
        except Exception as e:
            flash(f'Database Error: {str(e)}', 'danger')
            
    categories = database.get_categories()
    return render_template('edit.html', card=card, categories=categories)

@app.route('/delete/<int:card_id>', methods=['POST'])
def delete(card_id):
    """Endpoint to delete a flashcard."""
    card = database.get_card(card_id)
    if not card:
        flash('Error: Flashcard not found.', 'danger')
        return redirect(url_for('index'))
        
    try:
        database.delete_card(card_id)
        flash('Flashcard deleted successfully.', 'success')
    except Exception as e:
        flash(f'Error deleting flashcard: {str(e)}', 'danger')
        
    return redirect(url_for('index'))

@app.route('/quiz')
def quiz():
    """Active interactive quiz deck dashboard."""
    category_filter = request.args.get('category', '').strip()
    difficulty_filter = request.args.get('difficulty', '').strip()
    
    cat_filter = None if category_filter == 'All' or not category_filter else category_filter
    diff_filter = None if difficulty_filter == 'All' or not difficulty_filter else difficulty_filter
    
    # Retrieve cards
    quiz_cards = database.get_all_cards(category=cat_filter, difficulty=diff_filter)
    
    if not quiz_cards:
        if cat_filter or diff_filter:
            flash('No flashcards found matching the selected filters. Showing all instead.', 'warning')
            quiz_cards = database.get_all_cards()
            category_filter = 'All'
            difficulty_filter = 'All'
            
        if not quiz_cards:
            flash('Your card library is currently empty. Add some flashcards first to start studying!', 'warning')
            return redirect(url_for('add'))
            
    categories = database.get_categories()
    
    return render_template(
        'quiz.html',
        cards=quiz_cards,
        categories=categories,
        selected_category=category_filter or 'All',
        selected_difficulty=difficulty_filter or 'All'
    )

@app.route('/api/review/<int:card_id>', methods=['POST'])
def review_api(card_id):
    """AJAX API endpoint to record flashcard review stats."""
    data = request.get_json() or {}
    success = data.get('success', False)
    
    card = database.get_card(card_id)
    if not card:
        return jsonify({'error': 'Card not found'}), 404
        
    try:
        database.update_stats(card_id, success)
        # Fetch updated card statistics to return in AJAX response
        updated_card = database.get_card(card_id)
        
        return jsonify({
            'status': 'success',
            'card_id': card_id,
            'success_count': updated_card['success_count'],
            'fail_count': updated_card['fail_count']
        })
    except Exception as e:
        return jsonify({'error': f'Database update failed: {str(e)}'}), 500

if __name__ == '__main__':
    # Run the application locally
    app.run(debug=True, host='127.0.0.1', port=5000)
