import json
import math
from collections import defaultdict
from app import db
from app.models.book import Book, Rating
from app.models.user import User
from sqlalchemy import func

class BookRecommendationEngine:
    """Book recommendation system using collaborative filtering and content-based filtering"""
    
    def __init__(self):
        pass
    
    def get_user_ratings(self, user_id):
        """Get all ratings by a specific user"""
        ratings = Rating.query.filter_by(user_id=user_id).all()
        return {r.book_id: r.score for r in ratings}
    
    def get_book_ratings(self, book_id):
        """Get all ratings for a specific book"""
        ratings = Rating.query.filter_by(book_id=book_id).all()
        return {r.user_id: r.score for r in ratings}
    
    def calculate_user_similarity(self, user1_ratings, user2_ratings):
        """Calculate similarity between two users using Pearson correlation"""
        common_books = set(user1_ratings.keys()) & set(user2_ratings.keys())
        
        if len(common_books) < 2:
            return 0
        
        # Calculate means
        mean1 = sum(user1_ratings[book] for book in common_books) / len(common_books)
        mean2 = sum(user2_ratings[book] for book in common_books) / len(common_books)
        
        # Calculate numerator and denominators for Pearson correlation
        numerator = sum((user1_ratings[book] - mean1) * (user2_ratings[book] - mean2) 
                       for book in common_books)
        
        sum1 = sum((user1_ratings[book] - mean1) ** 2 for book in common_books)
        sum2 = sum((user2_ratings[book] - mean2) ** 2 for book in common_books)
        
        denominator = math.sqrt(sum1 * sum2)
        
        if denominator == 0:
            return 0
        
        return numerator / denominator
    
    def get_similar_users(self, user_id, limit=10):
        """Find users similar to the given user"""
        user_ratings = self.get_user_ratings(user_id)
        
        if not user_ratings:
            return []
        
        similarities = []
        
        # Get all users who have rated books
        all_users = db.session.query(Rating.user_id).distinct().all()
        
        for (other_user_id,) in all_users:
            if other_user_id == user_id:
                continue
                
            other_ratings = self.get_user_ratings(other_user_id)
            similarity = self.calculate_user_similarity(user_ratings, other_ratings)
            
            if similarity > 0:
                similarities.append((other_user_id, similarity))
        
        # Sort by similarity and return top users
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:limit]
    
    def collaborative_filtering_recommendations(self, user_id, limit=10):
        """Generate recommendations using collaborative filtering"""
        user_ratings = self.get_user_ratings(user_id)
        similar_users = self.get_similar_users(user_id, limit=20)
        
        if not similar_users:
            return []
        
        # Calculate weighted scores for unrated books
        book_scores = defaultdict(float)
        similarity_sums = defaultdict(float)
        
        for similar_user_id, similarity in similar_users:
            similar_user_ratings = self.get_user_ratings(similar_user_id)
            
            for book_id, rating in similar_user_ratings.items():
                if book_id not in user_ratings:  # Only recommend unrated books
                    book_scores[book_id] += similarity * rating
                    similarity_sums[book_id] += abs(similarity)
        
        # Calculate final scores
        recommendations = []
        for book_id, weighted_sum in book_scores.items():
            if similarity_sums[book_id] > 0:
                score = weighted_sum / similarity_sums[book_id]
                recommendations.append((book_id, score))
        
        # Sort by score and return top recommendations
        recommendations.sort(key=lambda x: x[1], reverse=True)
        return recommendations[:limit]
    
    def content_based_recommendations(self, user_id, limit=10):
        """Generate recommendations based on book content similarity"""
        user_ratings = self.get_user_ratings(user_id)
        
        if not user_ratings:
            return []
        
        # Get books the user has rated highly (>= 4.0)
        high_rated_books = [book_id for book_id, rating in user_ratings.items() 
                           if rating >= 4.0]
        
        if not high_rated_books:
            return []
        
        # Get categories from highly rated books
        liked_categories = set()
        liked_authors = set()
        
        for book_id in high_rated_books:
            book = Book.query.get(book_id)
            if book:
                try:
                    categories = json.loads(book.categories) if book.categories else []
                    liked_categories.update(categories)
                except:
                    pass
                
                try:
                    authors = json.loads(book.authors) if book.authors else []
                    liked_authors.update(authors)
                except:
                    pass
        
        # Find unrated books with similar content
        unrated_books = Book.query.filter(~Book.id.in_(user_ratings.keys())).all()
        
        book_scores = []
        
        for book in unrated_books:
            score = 0
            
            # Score based on matching categories
            try:
                book_categories = json.loads(book.categories) if book.categories else []
                category_matches = len(set(book_categories) & liked_categories)
                score += category_matches * 2
            except:
                pass
            
            # Score based on matching authors
            try:
                book_authors = json.loads(book.authors) if book.authors else []
                author_matches = len(set(book_authors) & liked_authors)
                score += author_matches * 3
            except:
                pass
            
            # Boost score for books with good average ratings
            if book.average_rating > 0:
                score += book.average_rating * 0.5
            
            if score > 0:
                book_scores.append((book.id, score))
        
        # Sort and return top recommendations
        book_scores.sort(key=lambda x: x[1], reverse=True)
        return book_scores[:limit]
    
    def get_recommendations(self, user_id, limit=10):
        """Get hybrid recommendations combining collaborative and content-based filtering"""
        collab_recs = self.collaborative_filtering_recommendations(user_id, limit=limit//2)
        content_recs = self.content_based_recommendations(user_id, limit=limit//2)
        
        # Combine recommendations
        all_recs = {}
        
        # Add collaborative filtering results with weight
        for book_id, score in collab_recs:
            all_recs[book_id] = score * 0.7  # 70% weight for collaborative
        
        # Add content-based results with weight
        for book_id, score in content_recs:
            if book_id in all_recs:
                all_recs[book_id] += score * 0.3  # 30% weight for content-based
            else:
                all_recs[book_id] = score * 0.3
        
        # Sort and return final recommendations
        final_recs = sorted(all_recs.items(), key=lambda x: x[1], reverse=True)
        return final_recs[:limit]
    
    def get_popular_books(self, limit=10, min_ratings=5):
        """Get popular books based on average rating and number of ratings"""
        books = Book.query.filter(
            Book.ratings_count >= min_ratings,
            Book.average_rating > 0
        ).order_by(
            (Book.average_rating * Book.ratings_count).desc()
        ).limit(limit).all()
        
        return [(book.id, book.average_rating) for book in books]
    
    def get_similar_books(self, book_id, limit=10):
        """Find books similar to the given book"""
        book = Book.query.get(book_id)
        if not book:
            return []
        
        try:
            book_categories = set(json.loads(book.categories)) if book.categories else set()
            book_authors = set(json.loads(book.authors)) if book.authors else set()
        except:
            book_categories = set()
            book_authors = set()
        
        similar_books = []
        
        # Find books by same authors
        if book_authors:
            for author in book_authors:
                books = Book.query.filter(
                    Book.authors.like(f'%"{author}"%'),
                    Book.id != book_id
                ).limit(5).all()
                
                for similar_book in books:
                    similar_books.append((similar_book.id, 3.0))  # Author match score
        
        # Find books in same categories
        if book_categories:
            for category in book_categories:
                books = Book.query.filter(
                    Book.categories.like(f'%"{category}"%'),
                    Book.id != book_id
                ).limit(5).all()
                
                for similar_book in books:
                    similar_books.append((similar_book.id, 2.0))  # Category match score
        
        # Remove duplicates and sort by score
        book_scores = {}
        for book_id, score in similar_books:
            if book_id in book_scores:
                book_scores[book_id] += score
            else:
                book_scores[book_id] = score
        
        final_recs = sorted(book_scores.items(), key=lambda x: x[1], reverse=True)
        return final_recs[:limit]