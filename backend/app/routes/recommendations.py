from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app.models.book import Book
from app.utils.recommendations import BookRecommendationEngine

recommendations_bp = Blueprint('recommendations', __name__)

@recommendations_bp.route('/', methods=['GET'])
@login_required
def get_recommendations():
    """Get personalized book recommendations for the current user"""
    limit = min(request.args.get('limit', 10, type=int), 50)
    
    engine = BookRecommendationEngine()
    
    # Get user's personalized recommendations
    recommendations = engine.get_recommendations(current_user.id, limit=limit)
    
    # If user has no recommendations (new user), fall back to popular books
    if not recommendations:
        popular_books = engine.get_popular_books(limit=limit, min_ratings=3)
        recommendations = popular_books
    
    # Get book details for recommendations
    recommended_books = []
    for book_id, score in recommendations:
        book = Book.query.get(book_id)
        if book:
            book_data = book.to_dict(user_id=current_user.id)
            book_data['recommendation_score'] = score
            recommended_books.append(book_data)
    
    return jsonify({
        'recommendations': recommended_books,
        'algorithm': 'hybrid' if any(r[1] for r in recommendations if isinstance(r[1], float) and r[1] > 0) else 'popularity'
    })

@recommendations_bp.route('/similar/<int:book_id>', methods=['GET'])
def get_similar_books(book_id):
    """Get books similar to a specific book"""
    limit = min(request.args.get('limit', 10, type=int), 50)
    
    book = Book.query.get_or_404(book_id)
    engine = BookRecommendationEngine()
    
    similar_books_ids = engine.get_similar_books(book_id, limit=limit)
    
    similar_books = []
    for similar_book_id, score in similar_books_ids:
        similar_book = Book.query.get(similar_book_id)
        if similar_book:
            book_data = similar_book.to_dict()
            book_data['similarity_score'] = score
            similar_books.append(book_data)
    
    return jsonify({
        'original_book': book.to_dict(),
        'similar_books': similar_books
    })

@recommendations_bp.route('/popular', methods=['GET'])
def get_popular_recommendations():
    """Get popular book recommendations"""
    limit = min(request.args.get('limit', 20, type=int), 50)
    min_ratings = request.args.get('min_ratings', 5, type=int)
    
    engine = BookRecommendationEngine()
    popular_book_ids = engine.get_popular_books(limit=limit, min_ratings=min_ratings)
    
    popular_books = []
    for book_id, rating in popular_book_ids:
        book = Book.query.get(book_id)
        if book:
            book_data = book.to_dict()
            book_data['popularity_score'] = rating
            popular_books.append(book_data)
    
    return jsonify({'popular_books': popular_books})

@recommendations_bp.route('/collaborative', methods=['GET'])
@login_required
def get_collaborative_recommendations():
    """Get recommendations using collaborative filtering only"""
    limit = min(request.args.get('limit', 10, type=int), 50)
    
    engine = BookRecommendationEngine()
    recommendations = engine.collaborative_filtering_recommendations(current_user.id, limit=limit)
    
    recommended_books = []
    for book_id, score in recommendations:
        book = Book.query.get(book_id)
        if book:
            book_data = book.to_dict(user_id=current_user.id)
            book_data['collaborative_score'] = score
            recommended_books.append(book_data)
    
    return jsonify({
        'recommendations': recommended_books,
        'algorithm': 'collaborative_filtering'
    })

@recommendations_bp.route('/content-based', methods=['GET'])
@login_required
def get_content_based_recommendations():
    """Get recommendations using content-based filtering only"""
    limit = min(request.args.get('limit', 10, type=int), 50)
    
    engine = BookRecommendationEngine()
    recommendations = engine.content_based_recommendations(current_user.id, limit=limit)
    
    recommended_books = []
    for book_id, score in recommendations:
        book = Book.query.get(book_id)
        if book:
            book_data = book.to_dict(user_id=current_user.id)
            book_data['content_score'] = score
            recommended_books.append(book_data)
    
    return jsonify({
        'recommendations': recommended_books,
        'algorithm': 'content_based_filtering'
    })

@recommendations_bp.route('/stats', methods=['GET'])
@login_required
def get_recommendation_stats():
    """Get statistics about the user's ratings and recommendations"""
    from app.models.book import Rating
    from app.models.user import User
    from sqlalchemy import func
    
    # User's rating statistics
    user_ratings = Rating.query.filter_by(user_id=current_user.id).all()
    
    if not user_ratings:
        return jsonify({
            'message': 'No ratings found. Rate some books to get personalized recommendations!',
            'stats': {
                'total_ratings': 0,
                'average_rating': 0,
                'favorite_categories': [],
                'favorite_authors': []
            }
        })
    
    # Calculate user statistics
    total_ratings = len(user_ratings)
    average_rating = sum(r.score for r in user_ratings) / total_ratings
    
    # Get favorite categories and authors
    category_counts = {}
    author_counts = {}
    
    for rating in user_ratings:
        if rating.score >= 4.0:  # Only high-rated books
            book = rating.book
            if book:
                try:
                    import json
                    categories = json.loads(book.categories) if book.categories else []
                    for category in categories:
                        category_counts[category] = category_counts.get(category, 0) + 1
                    
                    authors = json.loads(book.authors) if book.authors else []
                    for author in authors:
                        author_counts[author] = author_counts.get(author, 0) + 1
                except:
                    continue
    
    # Get top categories and authors
    favorite_categories = sorted(category_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    favorite_authors = sorted(author_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    
    # Global statistics for comparison
    total_users = User.query.count()
    total_books = Book.query.count()
    total_ratings_global = Rating.query.count()
    
    return jsonify({
        'stats': {
            'total_ratings': total_ratings,
            'average_rating': round(average_rating, 2),
            'favorite_categories': [{'name': cat, 'count': count} for cat, count in favorite_categories],
            'favorite_authors': [{'name': author, 'count': count} for author, count in favorite_authors]
        },
        'global_stats': {
            'total_users': total_users,
            'total_books': total_books,
            'total_ratings': total_ratings_global,
            'average_books_per_user': round(total_ratings_global / total_users, 1) if total_users > 0 else 0
        }
    })