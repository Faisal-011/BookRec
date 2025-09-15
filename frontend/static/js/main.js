// Main JavaScript functionality for BookRec
class BookRec {
    constructor() {
        this.initializeApp();
    }

    initializeApp() {
        this.bindEvents();
        this.initializeMobileMenu();
        this.initializeStarRatings();
        this.initializeBookCards();
        this.initializePurchaseLinks();
        this.initializeSearch();
    }

    bindEvents() {
        document.addEventListener('DOMContentLoaded', () => {
            // Initialize Feather icons
            if (typeof feather !== 'undefined') {
                feather.replace();
            }
        });
    }

    initializeMobileMenu() {
        const mobileToggle = document.querySelector('.nav-mobile-toggle');
        const navMenu = document.querySelector('.nav-menu');

        if (mobileToggle && navMenu) {
            mobileToggle.addEventListener('click', () => {
                navMenu.classList.toggle('active');
            });
        }
    }

    initializeStarRatings() {
        const starRatings = document.querySelectorAll('.star-rating');
        
        starRatings.forEach(rating => {
            const stars = rating.querySelectorAll('.star');
            const bookId = rating.dataset.bookId;
            
            stars.forEach((star, index) => {
                star.addEventListener('click', () => {
                    this.rateBook(bookId, index + 1, rating);
                });

                star.addEventListener('mouseenter', () => {
                    this.highlightStars(stars, index + 1);
                });

                star.addEventListener('mouseleave', () => {
                    this.resetStars(rating);
                });
            });
        });
    }

    highlightStars(stars, rating) {
        stars.forEach((star, index) => {
            if (index < rating) {
                star.classList.add('filled');
            } else {
                star.classList.remove('filled');
            }
        });
    }

    resetStars(ratingElement) {
        const currentRating = ratingElement.dataset.currentRating || 0;
        const stars = ratingElement.querySelectorAll('.star');
        
        stars.forEach((star, index) => {
            if (index < currentRating) {
                star.classList.add('filled');
            } else {
                star.classList.remove('filled');
            }
        });
    }

    async rateBook(bookId, rating, ratingElement) {
        try {
            const response = await fetch(`/api/books/${bookId}/rate`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    score: rating
                })
            });

            if (response.ok) {
                const data = await response.json();
                ratingElement.dataset.currentRating = rating;
                this.resetStars(ratingElement);
                this.showAlert('Book rated successfully!', 'success');
                
                // Update book stats if displayed
                this.updateBookStats(bookId, data.book_stats);
            } else {
                const error = await response.json();
                this.showAlert(error.error || 'Failed to rate book', 'error');
            }
        } catch (error) {
            console.error('Error rating book:', error);
            this.showAlert('Failed to rate book', 'error');
        }
    }

    updateBookStats(bookId, stats) {
        const bookCard = document.querySelector(`[data-book-id="${bookId}"]`);
        if (bookCard) {
            const ratingDisplay = bookCard.querySelector('.book-rating');
            if (ratingDisplay) {
                ratingDisplay.textContent = `★ ${stats.average_rating} (${stats.ratings_count})`;
            }
        }
    }

    initializeBookCards() {
        const bookCards = document.querySelectorAll('.book-card');
        
        bookCards.forEach(card => {
            const bookId = card.dataset.bookId;
            
            card.addEventListener('click', (e) => {
                // Don't navigate if clicking on buttons or links
                if (e.target.matches('button, a, .star, .btn')) {
                    return;
                }
                
                window.location.href = `/book/${bookId}`;
            });
        });
    }

    initializePurchaseLinks() {
        const purchaseButtons = document.querySelectorAll('.purchase-btn');
        
        purchaseButtons.forEach(button => {
            button.addEventListener('click', async (e) => {
                e.preventDefault();
                const bookId = button.dataset.bookId;
                await this.showPurchaseOptions(bookId);
            });
        });

        // Initialize existing purchase links with analytics
        const purchaseLinks = document.querySelectorAll('.purchase-link');
        purchaseLinks.forEach(link => {
            link.addEventListener('click', (e) => {
                this.trackPurchaseClick(link);
            });
        });
    }

    async showPurchaseOptions(bookId) {
        try {
            const response = await fetch(`/api/books/${bookId}/purchase-links`);
            if (response.ok) {
                const data = await response.json();
                this.displayPurchaseModal(data);
            }
        } catch (error) {
            console.error('Error fetching purchase links:', error);
            this.showAlert('Failed to load purchase options', 'error');
        }
    }

    displayPurchaseModal(data) {
        // Create modal HTML
        const modalHTML = `
            <div class="modal-overlay" onclick="this.remove()">
                <div class="modal-content" onclick="event.stopPropagation()">
                    <div class="modal-header">
                        <h3>Purchase "${data.title}"</h3>
                        <button class="modal-close" onclick="this.closest('.modal-overlay').remove()">
                            <i data-feather="x"></i>
                        </button>
                    </div>
                    <div class="modal-body">
                        <div class="purchase-options">
                            ${this.generatePurchaseLinksHTML(data.purchase_links)}
                        </div>
                        ${data.preview_links && Object.keys(data.preview_links).length > 0 ? `
                            <div class="preview-options">
                                <h4>Preview & More Info</h4>
                                ${this.generatePreviewLinksHTML(data.preview_links)}
                            </div>
                        ` : ''}
                    </div>
                </div>
            </div>
        `;

        // Add modal to page
        document.body.insertAdjacentHTML('beforeend', modalHTML);
        
        // Re-initialize Feather icons for the modal
        if (typeof feather !== 'undefined') {
            feather.replace();
        }

        // Add modal styles if not already present
        if (!document.getElementById('modal-styles')) {
            this.addModalStyles();
        }
    }

    generatePurchaseLinksHTML(purchaseLinks) {
        return Object.entries(purchaseLinks).map(([key, link]) => `
            <a href="${link.url}" target="_blank" rel="noopener noreferrer" 
               class="purchase-link ${key === 'google_books' ? 'primary' : ''}"
               onclick="bookRec.trackPurchaseClick(this, '${key}')">
                <i data-feather="${link.icon}"></i>
                <span>${link.name}</span>
            </a>
        `).join('');
    }

    generatePreviewLinksHTML(previewLinks) {
        return Object.entries(previewLinks).map(([key, link]) => `
            <a href="${link.url}" target="_blank" rel="noopener noreferrer" 
               class="purchase-link"
               onclick="bookRec.trackPreviewClick(this, '${key}')">
                <i data-feather="${link.icon}"></i>
                <span>${link.name}</span>
            </a>
        `).join('');
    }

    addModalStyles() {
        const styles = `
            <style id="modal-styles">
            .modal-overlay {
                position: fixed;
                top: 0;
                left: 0;
                right: 0;
                bottom: 0;
                background: rgba(0, 0, 0, 0.5);
                display: flex;
                align-items: center;
                justify-content: center;
                z-index: 1000;
                padding: var(--spacing-4);
            }

            .modal-content {
                background: var(--background);
                border-radius: var(--border-radius-lg);
                box-shadow: var(--shadow-lg);
                max-width: 600px;
                width: 100%;
                max-height: 80vh;
                overflow-y: auto;
            }

            .modal-header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                padding: var(--spacing-6);
                border-bottom: 1px solid var(--border-color);
            }

            .modal-header h3 {
                margin: 0;
                color: var(--text-primary);
            }

            .modal-close {
                background: transparent;
                border: none;
                cursor: pointer;
                color: var(--text-secondary);
                padding: var(--spacing-2);
                border-radius: var(--border-radius);
                transition: var(--transition);
            }

            .modal-close:hover {
                background: var(--background-muted);
                color: var(--text-primary);
            }

            .modal-body {
                padding: var(--spacing-6);
            }

            .purchase-options h4,
            .preview-options h4 {
                margin-bottom: var(--spacing-4);
                color: var(--text-primary);
            }

            .preview-options {
                margin-top: var(--spacing-6);
                padding-top: var(--spacing-6);
                border-top: 1px solid var(--border-light);
            }

            .purchase-options .purchase-link,
            .preview-options .purchase-link {
                margin-bottom: var(--spacing-3);
                width: 100%;
            }
            </style>
        `;
        document.head.insertAdjacentHTML('beforeend', styles);
    }

    trackPurchaseClick(linkElement, retailer = null) {
        // Track purchase link clicks for analytics
        const bookTitle = linkElement.closest('[data-book-title]')?.dataset.bookTitle || 'Unknown';
        const retailerName = retailer || linkElement.textContent.trim();
        
        console.log(`Purchase clicked: ${bookTitle} -> ${retailerName}`);
        
        // You can send this data to your analytics service
        // gtag('event', 'purchase_click', { book_title: bookTitle, retailer: retailerName });
    }

    trackPreviewClick(linkElement, source = null) {
        // Track preview link clicks
        const bookTitle = linkElement.closest('[data-book-title]')?.dataset.bookTitle || 'Unknown';
        const sourceName = source || linkElement.textContent.trim();
        
        console.log(`Preview clicked: ${bookTitle} -> ${sourceName}`);
    }

    initializeSearch() {
        const searchForm = document.querySelector('.search-form');
        const searchInput = document.querySelector('.search-input');
        
        if (searchForm) {
            searchForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.performSearch(searchInput.value.trim());
            });
        }

        // Auto-suggest functionality
        if (searchInput) {
            let debounceTimer;
            searchInput.addEventListener('input', (e) => {
                clearTimeout(debounceTimer);
                debounceTimer = setTimeout(() => {
                    this.showSearchSuggestions(e.target.value.trim());
                }, 300);
            });
        }
    }

    async performSearch(query) {
        if (!query) return;

        try {
            window.location.href = `/books?search=${encodeURIComponent(query)}`;
        } catch (error) {
            console.error('Search error:', error);
            this.showAlert('Search failed. Please try again.', 'error');
        }
    }

    async showSearchSuggestions(query) {
        if (query.length < 2) return;

        try {
            const response = await fetch(`/api/books?search=${encodeURIComponent(query)}&per_page=5`);
            if (response.ok) {
                const data = await response.json();
                this.displaySearchSuggestions(data.books);
            }
        } catch (error) {
            console.error('Error fetching suggestions:', error);
        }
    }

    displaySearchSuggestions(books) {
        // Implement search suggestions dropdown
        // This would create a dropdown with book suggestions
        console.log('Search suggestions:', books);
    }

    showAlert(message, type = 'info') {
        const alertsContainer = document.querySelector('.alerts') || this.createAlertsContainer();
        
        const alertHTML = `
            <div class="alert alert-${type}">
                <i data-feather="${this.getAlertIcon(type)}"></i>
                ${message}
                <button class="alert-close" onclick="this.parentElement.remove()">
                    <i data-feather="x"></i>
                </button>
            </div>
        `;
        
        alertsContainer.insertAdjacentHTML('afterbegin', alertHTML);
        
        // Re-initialize Feather icons
        if (typeof feather !== 'undefined') {
            feather.replace();
        }
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            const alert = alertsContainer.querySelector('.alert');
            if (alert) alert.remove();
        }, 5000);
    }

    createAlertsContainer() {
        const container = document.createElement('div');
        container.className = 'alerts';
        document.querySelector('.main-content').insertAdjacentElement('afterbegin', container);
        return container;
    }

    getAlertIcon(type) {
        const icons = {
            info: 'info',
            success: 'check-circle',
            warning: 'alert-triangle',
            error: 'alert-circle'
        };
        return icons[type] || 'info';
    }

    // Utility methods
    async fetchJSON(url, options = {}) {
        try {
            const response = await fetch(url, {
                headers: {
                    'Content-Type': 'application/json',
                    ...options.headers
                },
                ...options
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            return await response.json();
        } catch (error) {
            console.error('Fetch error:', error);
            throw error;
        }
    }

    formatAuthors(authors) {
        if (!authors || authors.length === 0) return 'Unknown Author';
        if (authors.length === 1) return authors[0];
        if (authors.length === 2) return authors.join(' and ');
        return authors.slice(0, -1).join(', ') + ', and ' + authors[authors.length - 1];
    }

    formatPublishedDate(dateString) {
        if (!dateString) return '';
        
        // Handle different date formats from Google Books API
        if (dateString.length === 4) {
            return dateString; // Year only
        } else if (dateString.length === 7) {
            const [year, month] = dateString.split('-');
            const monthNames = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                               'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
            return `${monthNames[parseInt(month) - 1]} ${year}`;
        } else {
            const date = new Date(dateString);
            return date.toLocaleDateString('en-US', { 
                year: 'numeric', 
                month: 'short', 
                day: 'numeric' 
            });
        }
    }

    truncateText(text, maxLength = 150) {
        if (!text || text.length <= maxLength) return text;
        return text.substring(0, maxLength).replace(/\s+\S*$/, '') + '...';
    }
}

// Initialize the app
const bookRec = new BookRec();

// Export for use in other scripts
if (typeof module !== 'undefined' && module.exports) {
    module.exports = BookRec;
}