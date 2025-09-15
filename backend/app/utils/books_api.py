import requests
import json
import time
from app import db
from app.models.book import Book

class GoogleBooksAPI:
    """Google Books API integration for importing books"""
    
    BASE_URL = 'https://www.googleapis.com/books/v1/volumes'
    
    def __init__(self):
        self.session = requests.Session()
        
    def search_books(self, query, max_results=40, start_index=0):
        """Search books using Google Books API"""
        params = {
            'q': query,
            'maxResults': min(max_results, 40),  # API limit is 40
            'startIndex': start_index,
            'printType': 'books'
        }
        
        try:
            response = self.session.get(self.BASE_URL, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error searching books: {e}")
            return None
            
    def get_book_details(self, book_id):
        """Get detailed information about a specific book"""
        try:
            response = self.session.get(f"{self.BASE_URL}/{book_id}", timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error getting book details: {e}")
            return None
            
    def parse_book_data(self, book_item):
        """Parse Google Books API response into our Book model format"""
        volume_info = book_item.get('volumeInfo', {})
        access_info = book_item.get('accessInfo', {})
        sale_info = book_item.get('saleInfo', {})
        
        # Get images with preference for higher resolution
        thumbnail_url = None
        image_url = None
        
        if 'imageLinks' in volume_info:
            images = volume_info['imageLinks']
            # Get the best available thumbnail
            thumbnail_url = (images.get('thumbnail') or 
                           images.get('smallThumbnail'))
            # Get the best available larger image
            image_url = (images.get('extraLarge') or
                        images.get('large') or 
                        images.get('medium') or 
                        images.get('small') or
                        thumbnail_url)
        
        # Extract purchase and preview links
        preview_link = volume_info.get('previewLink')
        info_link = volume_info.get('infoLink')
        canonical_link = volume_info.get('canonicalVolumeLink')
        
        # Try to get buy link from sale info
        buy_link = None
        if sale_info.get('saleability') == 'FOR_SALE' and 'buyLink' in sale_info:
            buy_link = sale_info['buyLink']
        elif canonical_link:
            # Use Google Books page as fallback for purchase options
            buy_link = canonical_link
        elif info_link:
            buy_link = info_link
        
        # Parse ISBNs
        isbn_10 = isbn_13 = None
        if 'industryIdentifiers' in volume_info:
            for identifier in volume_info['industryIdentifiers']:
                if identifier['type'] == 'ISBN_10':
                    isbn_10 = identifier['identifier']
                elif identifier['type'] == 'ISBN_13':
                    isbn_13 = identifier['identifier']
        
        book_data = {
            'google_books_id': book_item.get('id'),
            'title': volume_info.get('title', 'Unknown Title'),
            'authors': json.dumps(volume_info.get('authors', [])),
            'description': volume_info.get('description', ''),
            'isbn_10': isbn_10,
            'isbn_13': isbn_13,
            'published_date': volume_info.get('publishedDate', ''),
            'page_count': volume_info.get('pageCount'),
            'categories': json.dumps(volume_info.get('categories', [])),
            'thumbnail_url': thumbnail_url,
            'image_url': image_url,
            'preview_link': preview_link,
            'info_link': info_link,
            'buy_link': buy_link,
            'language': volume_info.get('language', 'en'),
            'publisher': volume_info.get('publisher', ''),
        }
        
        return book_data
        
    def import_book(self, book_item):
        """Import a single book into the database"""
        book_data = self.parse_book_data(book_item)
        
        # Check if book already exists
        existing_book = Book.query.filter_by(
            google_books_id=book_data['google_books_id']
        ).first()
        
        if existing_book:
            return existing_book
            
        # Create new book
        book = Book(**book_data)
        db.session.add(book)
        
        try:
            db.session.commit()
            return book
        except Exception as e:
            db.session.rollback()
            print(f"Error importing book: {e}")
            return None
            
    def import_books_by_query(self, query, max_books=200):
        """Import multiple books based on a search query"""
        imported_books = []
        books_per_request = 40
        start_index = 0
        
        while len(imported_books) < max_books:
            remaining = max_books - len(imported_books)
            current_max = min(books_per_request, remaining)
            
            print(f"Fetching books {start_index + 1} to {start_index + current_max}...")
            
            response = self.search_books(query, current_max, start_index)
            if not response or 'items' not in response:
                break
                
            for book_item in response['items']:
                book = self.import_book(book_item)
                if book:
                    imported_books.append(book)
                    
                # Small delay to be respectful to the API
                time.sleep(0.1)
                
            start_index += current_max
            
            # If we got fewer results than requested, we've reached the end
            if len(response.get('items', [])) < current_max:
                break
                
        return imported_books
        
    def import_popular_books(self):
        """Import popular books from various categories"""
        categories = [
            'bestsellers fiction',
            'classic literature',
            'science fiction',
            'mystery thriller',
            'romance',
            'fantasy',
            'biography',
            'history',
            'self help',
            'business',
            'technology',
            'health fitness'
        ]
        
        all_imported = []
        
        for category in categories:
            print(f"Importing books from category: {category}")
            books = self.import_books_by_query(category, 50)
            all_imported.extend(books)
            time.sleep(1)  # Longer pause between categories
            
        return all_imported