"""
Utility functions for generating purchase links from multiple book retailers
"""
import urllib.parse

class BookPurchaseLinksGenerator:
    """Generate purchase links for books from various online retailers"""
    
    @staticmethod
    def generate_purchase_links(book):
        """Generate purchase links for a book from various retailers"""
        links = {}
        
        # Get book identifiers
        title = book.title
        authors = book.authors
        isbn_10 = book.isbn_10
        isbn_13 = book.isbn_13
        
        # Parse authors from JSON if needed
        import json
        try:
            author_list = json.loads(authors) if authors else []
            primary_author = author_list[0] if author_list else ""
        except:
            primary_author = authors or ""
        
        # URL encode parameters for safety
        title_encoded = urllib.parse.quote_plus(title)
        author_encoded = urllib.parse.quote_plus(primary_author)
        
        # Google Books (primary source)
        if book.buy_link:
            links['google_books'] = {
                'name': 'Google Books',
                'url': book.buy_link,
                'icon': 'google'
            }
        
        # Amazon
        if isbn_13:
            links['amazon'] = {
                'name': 'Amazon',
                'url': f'https://www.amazon.com/s?k={isbn_13}&i=stripbooks',
                'icon': 'amazon'
            }
        elif isbn_10:
            links['amazon'] = {
                'name': 'Amazon',
                'url': f'https://www.amazon.com/s?k={isbn_10}&i=stripbooks',
                'icon': 'amazon'
            }
        else:
            links['amazon'] = {
                'name': 'Amazon',
                'url': f'https://www.amazon.com/s?k={title_encoded}+{author_encoded}&i=stripbooks',
                'icon': 'amazon'
            }
        
        # Barnes & Noble
        if isbn_13:
            links['barnes_noble'] = {
                'name': 'Barnes & Noble',
                'url': f'https://www.barnesandnoble.com/s/{isbn_13}',
                'icon': 'book-open'
            }
        else:
            search_query = f'{title_encoded}+{author_encoded}'.replace('+', '%20')
            links['barnes_noble'] = {
                'name': 'Barnes & Noble',
                'url': f'https://www.barnesandnoble.com/s/{search_query}',
                'icon': 'book-open'
            }
        
        # Book Depository (now part of Amazon but still active in some regions)
        search_query = f'{title_encoded}+{author_encoded}'
        links['book_depository'] = {
            'name': 'Book Depository',
            'url': f'https://www.bookdepository.com/search?searchTerm={search_query}',
            'icon': 'globe'
        }
        
        # Goodreads (for reviews and finding other retailers)
        links['goodreads'] = {
            'name': 'Goodreads',
            'url': f'https://www.goodreads.com/search?q={title_encoded}+{author_encoded}',
            'icon': 'star'
        }
        
        # WorldCat (library finder)
        if isbn_13:
            links['worldcat'] = {
                'name': 'Find in Library',
                'url': f'https://www.worldcat.org/isbn/{isbn_13}',
                'icon': 'library'
            }
        elif isbn_10:
            links['worldcat'] = {
                'name': 'Find in Library',
                'url': f'https://www.worldcat.org/isbn/{isbn_10}',
                'icon': 'library'
            }
        else:
            links['worldcat'] = {
                'name': 'Find in Library',
                'url': f'https://www.worldcat.org/search?q={title_encoded}+{author_encoded}',
                'icon': 'library'
            }
        
        # eBay (for used books)
        search_query = f'{title_encoded}+{author_encoded}+book'
        links['ebay'] = {
            'name': 'eBay (Used)',
            'url': f'https://www.ebay.com/sch/i.html?_nkw={search_query}&_sacat=267',
            'icon': 'tag'
        }
        
        return links
    
    @staticmethod
    def get_primary_purchase_link(book):
        """Get the primary/recommended purchase link for a book"""
        # Priority: Google Books (if available) -> Amazon -> Barnes & Noble
        links = BookPurchaseLinksGenerator.generate_purchase_links(book)
        
        if 'google_books' in links and book.buy_link:
            return links['google_books']
        elif 'amazon' in links:
            return links['amazon']
        elif 'barnes_noble' in links:
            return links['barnes_noble']
        else:
            # Fallback to first available link
            return list(links.values())[0] if links else None
    
    @staticmethod
    def get_preview_links(book):
        """Get preview/sample reading links for a book"""
        links = {}
        
        # Google Books preview
        if book.preview_link:
            links['google_preview'] = {
                'name': 'Preview on Google Books',
                'url': book.preview_link,
                'icon': 'eye'
            }
        
        # Google Books info page
        if book.info_link:
            links['google_info'] = {
                'name': 'More Info',
                'url': book.info_link,
                'icon': 'info'
            }
        
        return links