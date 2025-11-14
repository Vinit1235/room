import os
import sqlite3
import json
import random
import hashlib
import time
from datetime import datetime, timedelta
from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash, send_file
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import math

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('exports', exist_ok=True)

# Admin configuration
ADMIN_EMAIL = 'admin@roomies.com'

# Database initialization
def init_db():
    conn = sqlite3.connect('roomies.db')
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            name TEXT NOT NULL,
            phone TEXT,
            user_type TEXT DEFAULT 'student', -- student, owner, admin
            college_id INTEGER,
            is_verified BOOLEAN DEFAULT FALSE,
            verification_documents TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (college_id) REFERENCES colleges (id)
        )
    ''')
    
    # Colleges table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS colleges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            city TEXT NOT NULL,
            area TEXT,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Listings table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS listings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            price INTEGER NOT NULL,
            monthly_rent INTEGER NOT NULL,
            lat REAL NOT NULL,
            lng REAL NOT NULL,
            status TEXT DEFAULT 'available', -- available, occupied, premium
            type TEXT NOT NULL, -- pg, shared, studio, hostel
            college_id INTEGER,
            distance_to_college REAL,
            amenities TEXT,
            contact_number TEXT NOT NULL,
            owner_name TEXT NOT NULL,
            owner_id INTEGER,
            photos TEXT,
            occupancy_capacity INTEGER,
            verification_status BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (college_id) REFERENCES colleges (id),
            FOREIGN KEY (owner_id) REFERENCES users (id)
        )
    ''')
    
    # Reviews table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            listing_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
            comment TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (listing_id) REFERENCES listings (id),
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Admin logs table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admin_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            admin_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            details TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (admin_id) REFERENCES users (id)
        )
    ''')
    
    # Inquiries table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS inquiries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            listing_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            message TEXT,
            status TEXT DEFAULT 'pending', -- pending, resolved, rejected
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (listing_id) REFERENCES listings (id),
            FOREIGN KEY (student_id) REFERENCES users (id)
        )
    ''')
    
    # Ads table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            image_url TEXT NOT NULL,
            link_url TEXT NOT NULL,
            position TEXT NOT NULL, -- discover, listing, etc.
            is_active BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

# Initialize database
init_db()

# Helper functions
def get_db_connection():
    conn = sqlite3.connect('roomies.db')
    conn.row_factory = sqlite3.Row
    return conn

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate the great circle distance between two points on Earth"""
    R = 6371  # Earth's radius in kilometers
    
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c

def is_admin():
    return 'user_email' in session and session.get('user_email') == ADMIN_EMAIL

def login_required(f):
    def wrapper(*args, **kwargs):
        if 'user_email' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/discover')
def discover():
    conn = get_db_connection()
    colleges = conn.execute('SELECT * FROM colleges').fetchall()
    listings = conn.execute('SELECT * FROM listings WHERE status = "available"').fetchall()
    conn.close()
    
    # Convert to dict for JSON serialization
    colleges_data = [dict(college) for college in colleges]
    listings_data = [dict(listing) for listing in listings]
    
    return render_template('discover.html', colleges=colleges_data, listings=listings_data)

@app.route('/rooms')
def rooms():
    conn = get_db_connection()
    listings = conn.execute('''
        SELECT l.*, c.name as college_name, AVG(r.rating) as avg_rating 
        FROM listings l 
        LEFT JOIN colleges c ON l.college_id = c.id 
        LEFT JOIN reviews r ON l.id = r.listing_id 
        WHERE l.status = "available" 
        GROUP BY l.id
    ''').fetchall()
    conn.close()
    
    return render_template('rooms.html', listings=listings)

@app.route('/owners')
def owners():
    return render_template('owners.html')

@app.route('/admin')
@login_required
def admin():
    if not is_admin():
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    
    # Analytics
    total_users = conn.execute('SELECT COUNT(*) as count FROM users').fetchone()['count']
    total_listings = conn.execute('SELECT COUNT(*) as count FROM listings').fetchone()['count']
    listings_by_city = conn.execute('''
        SELECT c.city, COUNT(*) as count 
        FROM listings l 
        JOIN colleges c ON l.college_id = c.id 
        GROUP BY c.city
    ''').fetchall()
    
    # Recent activity
    recent_listings = conn.execute('''
        SELECT l.*, c.name as college_name 
        FROM listings l 
        JOIN colleges c ON l.college_id = c.id 
        ORDER BY l.created_at DESC 
        LIMIT 10
    ''').fetchall()
    
    pending_verifications = conn.execute('''
        SELECT * FROM users 
        WHERE user_type = "owner" AND is_verified = FALSE
    ''').fetchall()
    
    conn.close()
    
    return render_template('admin.html', 
                         total_users=total_users,
                         total_listings=total_listings,
                         listings_by_city=listings_by_city,
                         recent_listings=recent_listings,
                         pending_verifications=pending_verifications)

@app.route('/faq')
def faq():
    return render_template('faq.html')

@app.route('/terms')
def terms():
    return render_template('terms.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password_hash'], password):
            session['user_email'] = user['email']
            session['user_name'] = user['name']
            session['user_type'] = user['user_type']
            
            if user['email'] == ADMIN_EMAIL:
                return redirect(url_for('admin'))
            else:
                return redirect(url_for('discover'))
        else:
            flash('Invalid email or password')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        phone = request.form.get('phone', '')
        user_type = request.form.get('user_type', 'student')
        
        conn = get_db_connection()
        
        # Check if user already exists
        existing_user = conn.execute('SELECT id FROM users WHERE email = ?', (email,)).fetchone()
        if existing_user:
            flash('Email already registered')
            conn.close()
            return render_template('register.html')
        
        # Create new user
        password_hash = generate_password_hash(password)
        cursor = conn.execute('''
            INSERT INTO users (name, email, password_hash, phone, user_type)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, email, password_hash, phone, user_type))
        
        conn.commit()
        conn.close()
        
        flash('Registration successful! Please login.')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/api/search')
def api_search():
    query = request.args.get('q', '')
    conn = get_db_connection()
    
    # Search colleges
    colleges = conn.execute('''
        SELECT id, name, city, area 
        FROM colleges 
        WHERE name LIKE ? OR city LIKE ? OR area LIKE ?
        LIMIT 10
    ''', (f'%{query}%', f'%{query}%', f'%{query}%')).fetchall()
    
    conn.close()
    
    results = []
    for college in colleges:
        results.append({
            'id': college['id'],
            'name': college['name'],
            'city': college['city'],
            'area': college['area'] or ''
        })
    
    return jsonify(results)

@app.route('/api/listings')
def api_listings():
    college_id = request.args.get('college_id')
    max_distance = request.args.get('max_distance', 2.0, type=float)
    min_price = request.args.get('min_price', type=int)
    max_price = request.args.get('max_price', type=int)
    listing_type = request.args.get('type')
    
    conn = get_db_connection()
    
    query = '''
        SELECT l.*, c.name as college_name, c.latitude as college_lat, c.longitude as college_lng,
               AVG(r.rating) as avg_rating, COUNT(r.id) as review_count
        FROM listings l
        JOIN colleges c ON l.college_id = c.id
        LEFT JOIN reviews r ON l.id = r.listing_id
        WHERE 1=1
    '''
    params = []
    
    if college_id:
        query += ' AND l.college_id = ?'
        params.append(college_id)
    
    if listing_type:
        query += ' AND l.type = ?'
        params.append(listing_type)
    
    if min_price:
        query += ' AND l.monthly_rent >= ?'
        params.append(min_price)
    
    if max_price:
        query += ' AND l.monthly_rent <= ?'
        params.append(max_price)
    
    query += ' GROUP BY l.id'
    
    listings = conn.execute(query, params).fetchall()
    
    # Filter by distance if college_id is provided
    filtered_listings = []
    if college_id and college_id != 'all':
        college = conn.execute('SELECT * FROM colleges WHERE id = ?', (college_id,)).fetchone()
        if college:
            for listing in listings:
                distance = haversine_distance(
                    college['latitude'], college['longitude'],
                    listing['lat'], listing['lng']
                )
                if distance <= max_distance:
                    listing_dict = dict(listing)
                    listing_dict['distance'] = round(distance, 2)
                    filtered_listings.append(listing_dict)
    else:
        filtered_listings = [dict(listing) for listing in listings]
    
    conn.close()
    
    return jsonify(filtered_listings)

@app.route('/api/ai/suggest', methods=['POST'])
def ai_suggest():
    # Mock AI suggestions
    data = request.json
    budget = data.get('budget', 10000)
    preferred_city = data.get('preferred_city', 'Mumbai')
    amenities = data.get('amenities', [])
    
    conn = get_db_connection()
    suggestions = conn.execute('''
        SELECT l.*, c.name as college_name, AVG(r.rating) as avg_rating
        FROM listings l
        JOIN colleges c ON l.college_id = c.id
        LEFT JOIN reviews r ON l.id = r.listing_id
        WHERE c.city = ? AND l.monthly_rent <= ?
        GROUP BY l.id
        ORDER BY avg_rating DESC
        LIMIT 5
    ''', (preferred_city, budget)).fetchall()
    
    conn.close()
    
    suggestions_data = []
    for suggestion in suggestions:
        suggestions_data.append({
            'id': suggestion['id'],
            'title': suggestion['title'],
            'price': suggestion['monthly_rent'],
            'rating': round(suggestion['avg_rating'] or 0, 1),
            'distance': f"{random.randint(5, 15)} min walk",
            'match_score': random.randint(85, 98),
            'reason': f"Perfect match for your {preferred_city} preference and budget"
        })
    
    return jsonify({
        'suggestions': suggestions_data,
        'message': 'AI found these perfect matches for you!'
    })

@app.route('/export/csv')
def export_csv():
    college_id = request.args.get('college_id')
    
    conn = get_db_connection()
    query = '''
        SELECT l.title, l.description, l.monthly_rent, l.contact_number, 
               l.owner_name, l.amenities, l.lat, l.lng, c.name as college_name
        FROM listings l
        JOIN colleges c ON l.college_id = c.id
    '''
    
    if college_id and college_id != 'all':
        query += f' WHERE l.college_id = {college_id}'
    
    listings = conn.execute(query).fetchall()
    conn.close()
    
    # Create CSV
    import csv
    filename = f'exports/listings_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['Title', 'Description', 'Monthly Rent', 'Contact', 'Owner', 'Amenities', 'Latitude', 'Longitude', 'College'])
        
        for listing in listings:
            writer.writerow([
                listing['title'],
                listing['description'],
                listing['monthly_rent'],
                listing['contact_number'],
                listing['owner_name'],
                listing['amenities'],
                listing['lat'],
                listing['lng'],
                listing['college_name']
            ])
    
    return send_file(filename, as_attachment=True)

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file:
        filename = secure_filename(file.filename)
        timestamp = int(time.time())
        filename = f"{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        return jsonify({
            'success': True,
            'filename': filename,
            'url': f'/uploads/{filename}'
        })

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_file(os.path.join(app.config['UPLOAD_FOLDER'], filename))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)