from app import db
from datetime import datetime
from sqlalchemy import func

class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    google_books_id = db.Column(db.String(50), unique=True)  # For Google Books API integration
    title = db.Column(db.String(200), nullable=False)
    authors = db.Column(db.Text)  # JSON string of authors list
    description = db.Column(db.Text)
    isbn_10 = db.Column(db.String(10))
    isbn_13 = db.Column(db.String(13))
    published_date = db.Column(db.String(20))  # Can be year, year-month, or full date
    page_count = db.Column(db.Integer)
    categories = db.Column(db.Text)  # JSON string of categories list
    thumbnail_url = db.Column(db.String(500))
    image_url = db.Column(db.String(500))  # Higher resolution image
    preview_link = db.Column(db.String(500))  # Google Books preview
    info_link = db.Column(db.String(500))    # Google Books info page
    buy_link = db.Column(db.String(500))     # Purchase link
    average_rating = db.Column(db.Float, default=0.0)
    ratings_count = db.Column(db.Integer, default=0)
    language = db.Column(db.String(10), default='en')
    publisher = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship with ratings
    ratings = db.relationship('Rating', backref='book', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Book {self.title}>'
    
    def update_rating_stats(self):
        """Update average rating and count based on user ratings"""
        stats = db.session.query(
            func.avg(Rating.score).label('avg_rating'),
            func.count(Rating.id).label('count')
        ).filter(Rating.book_id == self.id).first()
        
        self.average_rating = round(stats.avg_rating, 2) if stats.avg_rating else 0.0
        self.ratings_count = stats.count or 0
        self.updated_at = datetime.utcnow()
        
    def get_user_rating(self, user_id):
        """Get the rating given by a specific user"""
        rating = Rating.query.filter_by(book_id=self.id, user_id=user_id).first()
        return rating.score if rating else None
    
    def to_dict(self, user_id=None):
        import json
        try:
            authors = json.loads(self.authors) if self.authors else []
        except:
            authors = [self.authors] if self.authors else []
            
        try:
            categories = json.loads(self.categories) if self.categories else []
        except:
            categories = [self.categories] if self.categories else []
        
        data = {
            'id': self.id,
            'google_books_id': self.google_books_id,
            'title': self.title,
            'authors': authors,
            'description': self.description,
            'isbn_10': self.isbn_10,
            'isbn_13': self.isbn_13,
            'published_date': self.published_date,
            'page_count': self.page_count,
            'categories': categories,
            'thumbnail_url': self.thumbnail_url,
            'image_url': self.image_url,
            'preview_link': self.preview_link,
            'info_link': self.info_link,
            'buy_link': self.buy_link,
            'average_rating': self.average_rating,
            'ratings_count': self.ratings_count,
            'language': self.language,
            'publisher': self.publisher
        }
        
        if user_id:
            data['user_rating'] = self.get_user_rating(user_id)
            
        return data

class Rating(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    score = db.Column(db.Float, nullable=False)  # Rating from 1.0 to 5.0
    review = db.Column(db.Text)  # Optional text review
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Ensure one rating per user per book
    __table_args__ = (db.UniqueConstraint('user_id', 'book_id', name='unique_user_book_rating'),)
    
    def __repr__(self):
        return f'<Rating {self.user_id}-{self.book_id}: {self.score}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'book_id': self.book_id,
            'score': self.score,
            'review': self.review,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }