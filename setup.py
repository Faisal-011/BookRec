#!/usr/bin/env python3
"""
BookRec Setup Script
Sets up the book recommendation system with initial data
"""

import os
import sys
from backend.app import create_app

def setup_database():
    """Initialize the database with tables"""
    print("Setting up database...")
    
    app = create_app()
    with app.app_context():
        from backend.app import db
        # Create all tables
        db.create_all()
        print("✓ Database tables created successfully")

def import_sample_books():
    """Import a sample of books from Google Books API"""
    print("\nImporting sample books...")
    print("This may take a few minutes...")
    
    try:
        app = create_app()
        with app.app_context():
            from backend.app.utils.books_api import GoogleBooksAPI
            
            api = GoogleBooksAPI()
            
            # Import a smaller sample for quick setup
            sample_categories = [
                'bestsellers fiction',
                'classic literature', 
                'science fiction',
                'programming'
            ]
            
            total_imported = 0
            for category in sample_categories:
                print(f"  Importing {category}...")
                books = api.import_books_by_query(category, 25)  # 25 books per category
                total_imported += len(books)
                print(f"  ✓ Imported {len(books)} books from {category}")
            
            print(f"✓ Successfully imported {total_imported} books total")
            
    except Exception as e:
        print(f"⚠ Error importing books: {e}")
        print("You can import books later using: python backend/import_books.py")

def create_sample_user():
    """Create a sample user for testing"""
    print("\nCreating sample user...")
    
    try:
        app = create_app()
        with app.app_context():
            from backend.app import db
            from backend.app.models.user import User
            
            # Check if user already exists
            existing_user = User.query.filter_by(username='demo').first()
            if existing_user:
                print("✓ Sample user 'demo' already exists")
                return
            
            # Create demo user
            demo_user = User(
                username='demo',
                email='demo@bookrec.com'
            )
            demo_user.set_password('demo123')
            
            db.session.add(demo_user)
            db.session.commit()
            
            print("✓ Created sample user: username='demo', password='demo123'")
            
    except Exception as e:
        print(f"⚠ Error creating sample user: {e}")

def main():
    """Main setup function"""
    print("🚀 Welcome to BookRec Setup!")
    print("This script will initialize your book recommendation system.")
    print()
    
    # Check if we're in the right directory
    if not os.path.exists('backend') or not os.path.exists('frontend'):
        print("❌ Error: Please run this script from the project root directory")
        print("Make sure you can see 'backend' and 'frontend' folders")
        sys.exit(1)
    
    try:
        # Setup database
        setup_database()
        
        # Create sample user
        create_sample_user()
        
        # Ask about importing books
        response = input("\nWould you like to import sample books? (y/N): ").lower().strip()
        if response in ['y', 'yes']:
            import_sample_books()
        else:
            print("Skipping book import. You can run 'python backend/import_books.py' later.")
        
        print("\n🎉 Setup completed successfully!")
        print("\nNext steps:")
        print("1. cd backend")
        print("2. pip install -r requirements.txt")
        print("3. python run.py")
        print("4. Open http://localhost:5000 in your browser")
        
        if response in ['y', 'yes']:
            print("\nSample user credentials:")
            print("  Username: demo")
            print("  Password: demo123")
        
    except KeyboardInterrupt:
        print("\n\n⚠ Setup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()