from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.book import Book, Rating
from app.utils.books_api import GoogleBooksAPI
from app.utils.purchase_links import BookPurchaseLinksGenerator
from sqlalchemy import or_, func

books_bp = Blueprint('books', __name__)

@books_bp.route('/', methods=['GET'])
def get_books():
    """Get paginated list of books with optional search and filtering"""
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 20, type=int), 100)
    search = request.args.get('search', '')
    category = request.args.get('category', '')
    author = request.args.get('author', '')
    sort = request.args.get('sort', 'popularity')
    
    query = Book.query
    
    # Apply search filter
    if search:
        query = query.filter(
            or_(
                Book.title.contains(search),
                Book.description.contains(search),
                Book.authors.contains(search)
            )
        )
    
    # Apply category filter
    if category:
        query = query.filter(Book.categories.contains(category))
    
    # Apply author filter
    if author:
        query = query.filter(Book.authors.contains(author))
    
    # Order by popularity (average rating * number of ratings)
    query = query.order_by((Book.average_rating * Book.ratings_count).desc())
    
    books_paginated = query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    user_id = current_user.id if current_user.is_authenticated else None
    
    return jsonify({
        'books': [book.to_dict(user_id=user_id) for book in books_paginated.items],
        'pagination': {
            'page': page,
            'pages': books_paginated.pages,
            'per_page': per_page,
            'total': books_paginated.total,
            'has_next': books_paginated.has_next,
            'has_prev': books_paginated.has_prev
        }
    })

@books_bp.route('/<int:book_id>', methods=['GET'])
def get_book(book_id):
    """Get details of a specific book"""
    book = Book.query.get_or_404(book_id)
    user_id = current_user.id if current_user.is_authenticated else None
    
    book_data = book.to_dict(user_id=user_id)
    
    # Add purchase links
    purchase_links = BookPurchaseLinksGenerator.generate_purchase_links(book)
    preview_links = BookPurchaseLinksGenerator.get_preview_links(book)
    primary_purchase = BookPurchaseLinksGenerator.get_primary_purchase_link(book)
    
    book_data['purchase_links'] = purchase_links
    book_data['preview_links'] = preview_links
    book_data['primary_purchase_link'] = primary_purchase
    
    return jsonify({'book': book_data})

@books_bp.route('/<int:book_id>/rate', methods=['POST'])
@login_required
def rate_book(book_id):
    """Rate a book"""
    book = Book.query.get_or_404(book_id)
    data = request.get_json()
    
    score = data.get('score')
    review = data.get('review', '')
    
    # Validate score
    if not score or not isinstance(score, (int, float)) or score < 1 or score > 5:
        return jsonify({'error': 'Score must be between 1 and 5'}), 400
    
    # Check if user already rated this book
    existing_rating = Rating.query.filter_by(
        user_id=current_user.id,
        book_id=book_id
    ).first()
    
    if existing_rating:
        # Update existing rating
        existing_rating.score = score
        existing_rating.review = review
    else:
        # Create new rating
        rating = Rating(
            user_id=current_user.id,
            book_id=book_id,
            score=score,
            review=review
        )
        db.session.add(rating)
    
    db.session.commit()
    
    # Update book's rating statistics
    book.update_rating_stats()
    db.session.commit()
    
    return jsonify({
        'message': 'Book rated successfully',
        'rating': {
            'score': score,
            'review': review
        },
        'book_stats': {
            'average_rating': book.average_rating,
            'ratings_count': book.ratings_count
        }
    })

@books_bp.route('/<int:book_id>/ratings', methods=['GET'])
def get_book_ratings(book_id):
    """Get all ratings for a book"""
    book = Book.query.get_or_404(book_id)
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 20, type=int), 100)
    
    ratings_query = Rating.query.filter_by(book_id=book_id).order_by(Rating.created_at.desc())
    ratings_paginated = ratings_query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    ratings_with_users = []
    for rating in ratings_paginated.items:
        rating_dict = rating.to_dict()
        rating_dict['username'] = rating.user.username
        ratings_with_users.append(rating_dict)
    
    return jsonify({
        'ratings': ratings_with_users,
        'pagination': {
            'page': page,
            'pages': ratings_paginated.pages,
            'per_page': per_page,
            'total': ratings_paginated.total
        }
    })

@books_bp.route('/popular', methods=['GET'])
def get_popular_books():
    """Get popular books"""
    limit = min(request.args.get('limit', 20, type=int), 100)
    min_ratings = request.args.get('min_ratings', 5, type=int)
    
    books = Book.query.filter(
        Book.ratings_count >= min_ratings
    ).order_by((Book.average_rating * Book.ratings_count).desc()).limit(limit).all()
    
    user_id = current_user.id if current_user.is_authenticated else None
    
    return jsonify({
        'books': [book.to_dict(user_id=user_id) for book in books]
    })

@books_bp.route('/categories', methods=['GET'])
def get_categories():
    """Get all book categories"""
    # This could be optimized with a proper categories table
    # For now, we'll extract from the categories JSON field
    categories = set()
    
    books_with_categories = Book.query.filter(Book.categories.isnot(None)).all()
    
    for book in books_with_categories:
        try:
            import json
            book_categories = json.loads(book.categories)
            categories.update(book_categories)
        except:
            continue
    
    return jsonify({'categories': sorted(list(categories))})

@books_bp.route('/authors', methods=['GET'])
def get_authors():
    """Get all book authors"""
    authors = set()
    
    books_with_authors = Book.query.filter(Book.authors.isnot(None)).all()
    
    for book in books_with_authors:
        try:
            import json
            book_authors = json.loads(book.authors)
            authors.update(book_authors)
        except:
            continue
    
    return jsonify({'authors': sorted(list(authors))})

@books_bp.route('/search', methods=['POST'])
def search_and_import():
    """Search for books using Google Books API and optionally import them"""
    if not current_user.is_authenticated:
        return jsonify({'error': 'Authentication required'}), 401
    
    data = request.get_json()
    query = data.get('query')
    import_books = data.get('import', False)
    
    if not query:
        return jsonify({'error': 'Search query is required'}), 400
    
    api = GoogleBooksAPI()
    results = api.search_books(query, max_results=20)
    
    if not results or 'items' not in results:
        return jsonify({'books': []})
    
    books = []
    for item in results['items']:
        book_data = api.parse_book_data(item)
        
        if import_books:
            # Import the book into our database
            book = api.import_book(item)
            if book:
                books.append(book.to_dict())
        else:
            # Just return the book data without importing
            books.append(book_data)
    
    return jsonify({'books': books})

@books_bp.route('/<int:book_id>/purchase-links', methods=['GET'])
def get_book_purchase_links(book_id):
    """Get purchase links for a specific book"""
    book = Book.query.get_or_404(book_id)
    
    purchase_links = BookPurchaseLinksGenerator.generate_purchase_links(book)
    preview_links = BookPurchaseLinksGenerator.get_preview_links(book)
    primary_purchase = BookPurchaseLinksGenerator.get_primary_purchase_link(book)
    
    return jsonify({
        'book_id': book_id,
        'title': book.title,
        'purchase_links': purchase_links,
        'preview_links': preview_links,
        'primary_purchase_link': primary_purchase
    })
