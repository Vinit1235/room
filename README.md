# Roomies - Student Accommodation Platform

A full-stack web application for finding and listing student accommodations across major Indian cities.

## Features

### For Students
- 🔍 **Advanced Search**: Find accommodations near your college with filters for price, amenities, and distance
- 🗺️ **Interactive Map**: Visualize properties and colleges on an interactive map with clustering
- ✅ **Verified Listings**: All properties are verified for safety and authenticity
- 📊 **AI Recommendations**: Get personalized property suggestions based on your preferences
- 📱 **Responsive Design**: Works seamlessly on desktop, tablet, and mobile devices

### For Property Owners
- 🏠 **Easy Listing**: Simple process to list your property with photos and details
- 🛡️ **Verified Tenants**: All students are verified with college ID and contact details
- 📈 **Analytics Dashboard**: Track inquiries and manage your properties
- 💰 **No Listing Fees**: Free to list properties with commission on successful rentals

### Admin Features
- 📊 **Comprehensive Analytics**: View platform statistics and user activity
- 👥 **User Management**: Manage student and owner accounts
- 📝 **Content Moderation**: Review and approve listings and user submissions
- 📊 **Data Export**: Export user and listing data for analysis

## Technology Stack

- **Backend**: Flask (Python)
- **Database**: SQLite3
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Maps**: Leaflet.js with OpenStreetMap
- **Styling**: Tailwind CSS
- **Icons**: Heroicons

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Git (for cloning the repository)

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd roomies
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run database seed script**
   ```bash
   python data/seed.py
   ```

5. **Start the application**
   ```bash
   python app.py
   ```

6. **Access the application**
   Open your browser and navigate to `http://localhost:5000`

## Demo Accounts

### Admin Account
- **Email**: `admin@roomies.com`
- **Password**: `password`
- **Access**: Full admin dashboard with analytics and user management

### Student Account
- **Email**: `student@example.com`
- **Password**: `password`
- **Access**: Student features - search, browse, and contact properties

### Owner Account
- **Email**: `owner@example.com`
- **Password**: `password`
- **Access**: Owner features - list properties and manage inquiries

## Database Schema

The application uses SQLite with the following main tables:

- **users**: User accounts (students, owners, admins)
- **colleges**: Engineering colleges with coordinates
- **listings**: Property listings with details and amenities
- **reviews**: User reviews and ratings
- **admin_logs**: Admin activity tracking
- **inquiries**: Student inquiries to property owners
- **ads**: Advertisement slots

## API Endpoints

### Authentication
- `POST /login` - User login
- `POST /register` - User registration
- `GET /logout` - User logout

### Listings
- `GET /api/listings` - Get all listings with filters
- `GET /api/search` - Search colleges and areas
- `GET /export/csv` - Export filtered listings to CSV

### AI Features
- `POST /api/ai/suggest` - Get AI-powered property suggestions

### File Upload
- `POST /upload` - Upload property photos and documents

## Configuration

### Environment Variables
Create a `.env` file in the root directory:

```env
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///roomies.db
UPLOAD_FOLDER=uploads
MAX_CONTENT_LENGTH=16777216
```

### Admin Configuration
Update the admin email in `config.py`:
```python
ADMIN_EMAIL = 'admin@roomies.com'
```

## File Structure

```
roomies/
├── app.py                 # Main Flask application
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── roomies.db            # SQLite database file
├── data/
│   └── seed.py           # Database seeding script
├── templates/            # Jinja2 templates
│   ├── base.html         # Base template
│   ├── index.html        # Homepage
│   ├── discover.html     # Property discovery page
│   ├── rooms.html        # Room listings page
│   ├── owners.html       # Property owner page
│   ├── admin.html        # Admin dashboard
│   ├── login.html        # Login page
│   ├── register.html     # Registration page
│   ├── faq.html          # FAQ page
│   ├── terms.html        # Terms of service
│   └── contact.html      # Contact page
├── static/               # Static assets
│   ├── css/
│   │   └── style.css     # Custom styles
│   └── js/
│       └── main.js       # Main JavaScript file
├── uploads/              # Uploaded files
└── exports/              # Exported CSV files
```

## Features in Detail

### Interactive Map
- Uses Leaflet.js with OpenStreetMap tiles
- Displays colleges and properties with custom markers
- Implements marker clustering for better performance
- Shows property details in popup windows

### Search and Filtering
- Real-time search with autocomplete
- Multiple filter options (price, distance, amenities, property type)
- Sort results by distance, price, or rating
- Export filtered results to CSV

### AI Recommendations
- Mock AI endpoint for property suggestions
- Considers budget, location, and preferences
- Shows match percentage and reasoning

### File Upload System
- Secure file upload with validation
- Supports images and documents
- Stores files locally with unique names
- Integration with property listing process

## Security Features

- Password hashing using Werkzeug
- CSRF protection on forms
- File upload validation and sanitization
- SQL injection prevention through parameterized queries
- XSS protection through template escaping

## Performance Optimizations

- Lazy loading for images
- Database query optimization
- Client-side caching
- Compressed static assets
- Efficient map rendering with clustering

## Browser Support

- Chrome 80+
- Firefox 75+
- Safari 13+
- Edge 80+
- Mobile browsers (iOS Safari, Chrome Mobile)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support, please contact:
- Email: support@roomies.com
- Phone: +91 98765 43210
- Working Hours: 24/7 support available

## Roadmap

### Upcoming Features
- [ ] Real-time chat between students and owners
- [ ] Mobile app for iOS and Android
- [ ] Payment gateway integration
- [ ] Advanced AI recommendations
- [ ] Virtual property tours
- [ ] Review and rating system
- [ ] Push notifications

### Technical Improvements
- [ ] Redis caching
- [ ] Elasticsearch integration
- [ ] Microservices architecture
- [ ] Docker containerization
- [ ] CI/CD pipeline
- [ ] Automated testing suite

---

Built with ❤️ for students across India.