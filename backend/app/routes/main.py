from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from app.models.book import Book, Rating

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@main_bp.route('/dashboard')
@login_required
def dashboard():
    """User dashboard"""
    # Get user's recent ratings
    recent_ratings = Rating.query.filter_by(user_id=current_user.id)\
                               .order_by(Rating.created_at.desc())\
                               .limit(5).all()
    
    # Get some stats
    total_ratings = Rating.query.filter_by(user_id=current_user.id).count()
    
    # Get popular books for new users
    popular_books = Book.query.filter(Book.ratings_count >= 3)\
                             .order_by((Book.average_rating * Book.ratings_count).desc())\
                             .limit(10).all()
    
    return render_template('dashboard.html',
                         user=current_user,
                         recent_ratings=recent_ratings,
                         total_ratings=total_ratings,
                         popular_books=popular_books)

@main_bp.route('/books')
def books_page():
    """Books browsing page"""
    return render_template('books.html')

@main_bp.route('/book/<int:book_id>')
def book_detail(book_id):
    """Individual book detail page"""
    book = Book.query.get_or_404(book_id)
    user_rating = None
    
    if current_user.is_authenticated:
        rating = Rating.query.filter_by(user_id=current_user.id, book_id=book_id).first()
        user_rating = rating.score if rating else None
    
    return render_template('book_detail.html', book=book, user_rating=user_rating)

@main_bp.route('/recommendations')
@login_required
def recommendations_page():
    """Recommendations page"""
    return render_template('recommendations.html')

@main_bp.route('/profile')
@login_required
def profile_page():
    """User profile page"""
    return render_template('profile.html', user=current_user)