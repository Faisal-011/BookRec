# Book Recommendation System

A modern, minimalistic book recommendation system that allows users to discover, rate, and get personalized book recommendations based on their reading preferences.

## Features

- **User Authentication**: Secure registration and login system
- **Book Database**: Large collection of books imported from Google Books API
- **Rating System**: Users can rate books from 1-5 stars with optional reviews
- **Smart Recommendations**: 
  - Collaborative filtering based on similar users
  - Content-based filtering using book metadata
  - Hybrid approach combining both methods
- **Beautiful Interface**: Clean, minimalistic, and responsive design
- **Search & Discovery**: Advanced search and filtering capabilities

## Technology Stack

### Backend
- **Flask**: Python web framework
- **SQLAlchemy**: Database ORM
- **Flask-Login**: User authentication
- **Google Books API**: Book data source

### Frontend
- **HTML5 & CSS3**: Modern web standards
- **JavaScript (ES6+)**: Interactive functionality
- **Responsive Design**: Mobile-first approach

### Database
- **SQLite**: Development database (easily switchable to PostgreSQL)

## Installation & Setup

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd book-recommendation-system
```

### 2. Set Up Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate
pip install -r requirements.txt
```

### 3. Environment Configuration
```bash
cp ../.env.example .env
# Edit .env file with your configuration
```

### 4. Initialize Database
```bash
python run.py
# This will create the database tables automatically
```

### 5. Import Books (Optional)
```bash
python import_books.py
# This will import popular books from various categories
# Process may take several minutes
```

### 6. Run the Application
```bash
python run.py
```

The application will be available at `http://localhost:5000`

## Project Structure

```
book-recommendation-system/
├── backend/
│   ├── app/
│   │   ├── models/          # Database models
│   │   ├── routes/          # API endpoints
│   │   ├── utils/           # Utility functions
│   │   └── __init__.py      # App factory
│   ├── run.py               # Application entry point
│   ├── import_books.py      # Book import script
│   └── requirements.txt     # Python dependencies
├── frontend/
│   ├── templates/           # HTML templates
│   └── static/             # CSS, JS, images
├── tests/                   # Test files
├── .env.example            # Environment template
└── README.md               # This file
```

## API Endpoints

### Authentication
- `POST /auth/register` - User registration
- `POST /auth/login` - User login
- `GET /auth/logout` - User logout
- `GET /auth/profile` - User profile

### Books
- `GET /api/books/` - Get books with pagination and filters
- `GET /api/books/<id>` - Get specific book details
- `POST /api/books/<id>/rate` - Rate a book
- `GET /api/books/<id>/ratings` - Get book ratings
- `GET /api/books/popular` - Get popular books
- `POST /api/books/search` - Search and import books

### Recommendations
- `GET /api/recommendations/` - Get personalized recommendations
- `GET /api/recommendations/similar/<id>` - Get similar books
- `GET /api/recommendations/popular` - Get popular recommendations
- `GET /api/recommendations/stats` - Get user statistics

## Database Schema

### Users
- ID, username, email, password_hash, created_at
- One-to-many relationship with ratings

### Books
- ID, title, authors, description, ISBN, categories, etc.
- Metadata from Google Books API
- Rating statistics (average, count)

### Ratings
- User-book rating pairs
- Score (1-5), optional review, timestamps
- Unique constraint per user-book combination

## Recommendation Algorithm

The system uses a hybrid approach:

1. **Collaborative Filtering** (70% weight)
   - Finds users with similar rating patterns
   - Uses Pearson correlation coefficient
   - Recommends books liked by similar users

2. **Content-Based Filtering** (30% weight)
   - Analyzes book metadata (categories, authors)
   - Recommends books similar to user's highly-rated books
   - Considers book popularity and ratings

3. **Fallback Strategy**
   - New users get popular books
   - Combines multiple recommendation sources

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Future Enhancements

- [ ] Machine learning-based recommendations
- [ ] Social features (friend connections, sharing)
- [ ] Advanced book metadata (reading level, themes)
- [ ] Reading progress tracking
- [ ] Book availability integration
- [ ] Mobile app version

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

If you encounter any issues or have questions, please open an issue on GitHub or contact the maintainers.