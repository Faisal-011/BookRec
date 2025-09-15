"""
Script to import books from Google Books API
Usage: python import_books.py
"""

from app import create_app
from app.utils.books_api import GoogleBooksAPI

def main():
    app = create_app()
    with app.app_context():
        api = GoogleBooksAPI()
        
        print("Starting book import from Google Books API...")
        print("This will import popular books from various categories.")
        print("The process may take several minutes...")
        
        try:
            imported_books = api.import_popular_books()
            print(f"\nSuccessfully imported {len(imported_books)} books!")
            
            # Show some statistics
            from app.models.book import Book
            total_books = Book.query.count()
            print(f"Total books in database: {total_books}")
            
        except Exception as e:
            print(f"Error during import: {e}")
            
        print("Import completed!")

if __name__ == '__main__':
    main()