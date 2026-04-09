from flask import Flask, render_template, request, redirect, session, url_for, send_from_directory, flash, jsonify
import hashlib
import json
from time import time
import sqlite3
import os
import requests
from dotenv import load_dotenv
from werkzeug.utils import secure_filename
from datetime import datetime
from functools import wraps
import qrcode
from io import BytesIO
import base64
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import traceback
import logging
import os
from dotenv import load_dotenv
# Use direct REST calls via `requests` to the Generative Language API

load_dotenv()   # VERY IMPORTANT
app = Flask(__name__)
app.secret_key = os.urandom(24)

# Load .env file if present
load_dotenv()

# Configure upload folder
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Email configuration (update these with your actual email settings)
EMAIL_ADDRESS = "prosdgunal@gmail.com"
EMAIL_PASSWORD = "emsc itqu ixmc ltkg"  # Use app-specific password for Gmail
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

# Create upload folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Gemini / Generative API configuration (set via environment)
# -----------------------------
# LOAD ENV VARIABLES
# -----------------------------
from dotenv import load_dotenv
import os

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or ''
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")

# Sanitize API key (strip surrounding quotes/whitespace)
GEMINI_API_KEY = GEMINI_API_KEY.strip().strip('"').strip("'")
if not GEMINI_API_KEY:
    logging.warning('GEMINI_API_KEY not set; /api/chat will return a helpful error until configured.')

# Admin credentials (in production, store securely)
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

class Blockchain:
    def __init__(self):
        self.chain = []
        self.current_transactions = []
        self.new_block(previous_hash='1', proof=100)  # Genesis block

    def new_block(self, proof, previous_hash=None):
        block = {
            'index': len(self.chain) + 1,
            'timestamp': time(),
            'transactions': self.current_transactions,
            'proof': proof,
            'previous_hash': previous_hash or self.hash(self.chain[-1]),
        }
        self.current_transactions = []
        self.chain.append(block)
        return block

    def new_transaction(self, sender, file_id, recipient, action):
        self.current_transactions.append({
            'sender': sender,
            'file_id': file_id,
            'recipient': recipient,
            'action': action,
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        return self.last_block['index'] + 1

    @staticmethod
    def hash(block):
        block_string = json.dumps(block, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    @property
    def last_block(self):
        return self.chain[-1]

blockchain = Blockchain()

# Initialize SQLite database
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    
    # Create users table
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                 username TEXT UNIQUE,
                 password TEXT,
                 name TEXT,
                 dob TEXT,
                 address TEXT,
                 email TEXT,
                 user_type TEXT DEFAULT 'user')''')
    
    # Create files table with verification status and QR code
    c.execute('''CREATE TABLE IF NOT EXISTS files
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                 user_id INTEGER,
                 file_hash TEXT,
                 file_name TEXT,
                 original_filename TEXT,
                 upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                 verified INTEGER DEFAULT 0,
                 verified_by INTEGER,
                 verification_date TIMESTAMP,
                 verification_notes TEXT,
                 qr_code TEXT,
                 verification_token TEXT,
                 FOREIGN KEY(user_id) REFERENCES users(id),
                 FOREIGN KEY(verified_by) REFERENCES users(id))''')
    
    # Create admin if not exists
    c.execute("SELECT * FROM users WHERE username=?", (ADMIN_USERNAME,))
    if not c.fetchone():
        c.execute("INSERT INTO users (username, password, name, user_type) VALUES (?, ?, ?, ?)",
                 (ADMIN_USERNAME, ADMIN_PASSWORD, "Admin", "admin"))
    
    conn.commit()
    conn.close()

init_db()

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def generate_qr_code(data):
    """Generate QR code and return as base64 string"""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    
    img_io = BytesIO()
    img.save(img_io, 'PNG')
    img_io.seek(0)
    img_base64 = base64.b64encode(img_io.getvalue()).decode()
    return f"data:image/png;base64,{img_base64}"

def send_verification_email(user_email, username, filename, status, notes=""):
    """Send verification email to user"""
    try:
        msg = MIMEMultipart()
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = user_email
        
        if status == 'approved':
            subject = f"Document Verification - APPROVED: {filename}"
            body = f"""
            <html>
                <body style="font-family: Arial, sans-serif;">
                    <div style="background-color: #d4edda; padding: 15px; border-radius: 5px; border-left: 4px solid #28a745;">
                        <h2 style="color: #28a745;">✓ Document Approved</h2>
                        <p>Dear <strong>{username}</strong>,</p>
                        <p>Your document <strong>{filename}</strong> has been <strong style="color: #28a745;">APPROVED</strong> by the administrator.</p>
                        <p><strong>Verification Notes:</strong> {notes if notes else 'No additional notes'}</p>
                        <p>Your document has been successfully verified and added to the blockchain.</p>
                        <p>Thank you for using our Blockchain Certificate system.</p>
                        <hr>
                        <p style="font-size: 12px; color: #666;">This is an automated message. Please do not reply to this email.</p>
                    </div>
                </body>
            </html>
            """
        else:
            subject = f"Document Verification - REJECTED: {filename}"
            body = f"""
            <html>
                <body style="font-family: Arial, sans-serif;">
                    <div style="background-color: #f8d7da; padding: 15px; border-radius: 5px; border-left: 4px solid #dc3545;">
                        <h2 style="color: #dc3545;">✗ Document Rejected</h2>
                        <p>Dear <strong>{username}</strong>,</p>
                        <p>Your document <strong>{filename}</strong> has been <strong style="color: #dc3545;">REJECTED</strong> by the administrator.</p>
                        <p><strong>Rejection Reason:</strong> {notes if notes else 'Please contact administrator for more information'}</p>
                        <p>Please review the feedback and resubmit your document with corrections.</p>
                        <p>Thank you for using our Blockchain Certificate system.</p>
                        <hr>
                        <p style="font-size: 12px; color: #666;">This is an automated message. Please do not reply to this email.</p>
                    </div>
                </body>
            </html>
            """
        
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'html'))
        
        # Send email
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# Decorator to check if user is logged in
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Decorator to check if user is admin
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_type' not in session or session['user_type'] != 'admin':
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

# Routes
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ? AND password = ?', 
                          (username, password)).fetchone()
        conn.close()

        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['user_type'] = user['user_type']
            
            if user['user_type'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('user_dashboard'))
        else:
            flash('Invalid username or password', 'danger')
            return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        name = request.form.get('name')
        dob = request.form.get('dob')
        address = request.form.get('address')
        email = request.form.get('email')

        conn = get_db_connection()
        try:
            conn.execute('''
                INSERT INTO users (username, password, name, dob, address, email) 
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (username, password, name, dob, address, email))
            conn.commit()
            flash('Registration successful! Please login', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username already exists', 'danger')
        finally:
            conn.close()

    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# Admin Routes
@app.route('/admin/login', methods=['GET'])
def admin_login():
    if 'user_type' in session and session['user_type'] == 'admin':
        return redirect(url_for('admin_dashboard'))
    return render_template('admin_login.html')

@app.route('/admin/login', methods=['POST'])
def admin_login_post():
    username = request.form.get('username')
    password = request.form.get('password')
    
    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        session['user_id'] = 1
        session['username'] = ADMIN_USERNAME
        session['user_type'] = 'admin'
        return redirect(url_for('admin_dashboard'))
    else:
        flash('Invalid admin credentials', 'danger')
        return redirect(url_for('admin_login'))

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    conn = get_db_connection()
    
    # Get pending verifications with QR codes
    pending_files = conn.execute('''
        SELECT f.id, f.original_filename, u.username, f.upload_date, f.qr_code, f.file_hash
        FROM files f JOIN users u ON f.user_id = u.id 
        WHERE f.verified = 0
    ''').fetchall()
    
    # Get all users
    users = conn.execute('SELECT id, username, name FROM users WHERE user_type = "user"').fetchall()
    
    # Get verification stats
    stats = conn.execute('''
        SELECT 
            COUNT(*) as total_files,
            SUM(verified = 1) as verified_files,
            (SELECT COUNT(*) FROM users WHERE user_type = "user") as total_users
        FROM files
    ''').fetchone()
    
    conn.close()
    
    return render_template('admin_dashboard.html', 
                         pending_files=pending_files,
                         users=users,
                         stats=stats)

@app.route('/admin/verify', methods=['POST'])
@admin_required
def verify_file():
    file_id = request.form.get('file_id')
    status = request.form.get('status') == 'approve'
    notes = request.form.get('notes', '')
    
    conn = get_db_connection()
    
    # Get file and user info
    file_info = conn.execute('''
        SELECT f.original_filename, f.file_hash, u.email, u.username
        FROM files f JOIN users u ON f.user_id = u.id
        WHERE f.id = ?
    ''', (file_id,)).fetchone()
    
    # Update verification status
    conn.execute('''
        UPDATE files SET 
            verified = ?,
            verified_by = ?,
            verification_date = CURRENT_TIMESTAMP,
            verification_notes = ?
        WHERE id = ?
    ''', (1 if status else -1, session['user_id'], notes, file_id))
    
    # Add to blockchain
    action = "approved" if status else "rejected"
    blockchain.new_transaction(session['username'], file_id, "System", f"Verification {action}")
    
    conn.commit()
    conn.close()
    
    # Send verification email
    if file_info and file_info['email']:
        send_verification_email(
            file_info['email'],
            file_info['username'],
            file_info['original_filename'],
            'approved' if status else 'rejected',
            notes
        )
    
    flash(f"Document {action} successfully and email sent to user", "success")
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/files')
@admin_required
def view_all_files():
    conn = get_db_connection()
    files = conn.execute('''
        SELECT f.id, f.original_filename, u.username, f.upload_date, 
               f.verified, f.verification_notes, f.qr_code,
               CASE 
                   WHEN f.verified = 1 THEN 'Verified'
                   WHEN f.verified = -1 THEN 'Rejected'
                   ELSE 'Pending Verification'
               END as status
        FROM files f
        JOIN users u ON f.user_id = u.id
        ORDER BY f.upload_date DESC
    ''').fetchall()
    conn.close()
    
    return render_template('admin_files.html', files=files)

@app.route('/admin/transactions')
@admin_required
def view_all_transactions():
    all_transactions = []
    for block in blockchain.chain:
        for transaction in block['transactions']:
            # Add block index to each transaction for reference
            transaction_with_block = dict(transaction)
            transaction_with_block['block_index'] = block['index']
            all_transactions.append(transaction_with_block)
    
    # Add pending transactions
    for transaction in blockchain.current_transactions:
        transaction_with_block = dict(transaction)
        transaction_with_block['block_index'] = 'Pending'
        all_transactions.append(transaction_with_block)
    
    return render_template('transactions.html', 
                         transactions=all_transactions,
                         blockchain=blockchain)

@app.route('/admin/logout')
def admin_logout():
    session.clear()
    return redirect(url_for('admin_login'))

# User Routes
@app.route('/user/dashboard')
@login_required
def user_dashboard():
    conn = get_db_connection()
    
    # Get user's files
    files = conn.execute('''
        SELECT f.id, f.original_filename, f.upload_date, 
               f.verified, f.verification_notes,
               CASE 
                   WHEN f.verified = 1 THEN 'Verified'
                   WHEN f.verified = -1 THEN 'Rejected'
                   ELSE 'Pending Verification'
               END as status,
               u.username as verified_by,
               f.verification_date
        FROM files f
        LEFT JOIN users u ON f.verified_by = u.id
        WHERE f.user_id = ?
        ORDER BY f.upload_date DESC
    ''', (session['user_id'],)).fetchall()
    
    # Get user info
    user = conn.execute('SELECT name, dob, address FROM users WHERE id = ?', 
                       (session['user_id'],)).fetchone()
    
    conn.close()
    
    return render_template('user_dashboard.html', files=files, user=user)

@app.route('/upload', methods=['POST'])
@login_required
def upload_file():
    if 'file' not in request.files:
        flash('No file selected', 'danger')
        return redirect(url_for('user_dashboard'))
    
    file = request.files['file']
    if file.filename == '':
        flash('No file selected', 'danger')
        return redirect(url_for('user_dashboard'))
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Calculate file hash
        with open(filepath, 'rb') as f:
            file_hash = hashlib.sha256(f.read()).hexdigest()
        
        # Generate QR code with file hash
        qr_code_base64 = generate_qr_code(file_hash)
        
        # Store file info in database
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO files (user_id, file_hash, file_name, original_filename, qr_code) 
            VALUES (?, ?, ?, ?, ?)
        ''', (session['user_id'], file_hash, filename, file.filename, qr_code_base64))
        file_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # Add to blockchain
        blockchain.new_transaction(session['username'], file_id, "System", "Document uploaded")
        
        flash('Document uploaded successfully and pending verification', 'success')
        return redirect(url_for('user_dashboard'))
    
    flash('Invalid file type. Allowed: PDF, DOC, DOCX', 'danger')
    return redirect(url_for('user_dashboard'))

@app.route('/download/<int:file_id>')
@login_required
def download_file(file_id):
    conn = get_db_connection()
    file = conn.execute('''
        SELECT file_name, original_filename 
        FROM files 
        WHERE id = ? AND (user_id = ? OR ? = (SELECT id FROM users WHERE user_type = "admin"))
    ''', (file_id, session['user_id'], session.get('user_id'))).fetchone()
    conn.close()
    
    if file:
        return send_from_directory(
            app.config['UPLOAD_FOLDER'], 
            file['file_name'], 
            as_attachment=True, 
            download_name=file['original_filename']
        )
    else:
        flash('File not found or access denied', 'danger')
        return redirect(url_for('user_dashboard' if session.get('user_type') == 'user' else 'admin_dashboard'))

@app.route('/transactions')
@login_required
def view_transactions():
    all_transactions = []
    for block in blockchain.chain:
        for transaction in block['transactions']:
            if transaction['sender'] == session['username'] or transaction['recipient'] == session['username']:
                transaction_with_block = dict(transaction)
                transaction_with_block['block_index'] = block['index']
                all_transactions.append(transaction_with_block)
    
    # Add relevant pending transactions
    for transaction in blockchain.current_transactions:
        if transaction['sender'] == session['username'] or transaction['recipient'] == session['username']:
            transaction_with_block = dict(transaction)
            transaction_with_block['block_index'] = 'Pending'
            all_transactions.append(transaction_with_block)
    
    return render_template('transactions.html',
                         transactions=all_transactions,
                         blockchain=blockchain)


@app.route('/api/chat', methods=['POST'])
def api_chat():
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'not_authenticated'}), 401

        data = request.get_json()
        message = data.get("message", "").strip()

        if not message:
            return jsonify({'error': 'No message provided'}), 400

        # Ensure API key is available
        if not GEMINI_API_KEY:
            # Return a friendly assistant response so the UI doesn't show a 502/401
            msg = 'AI assistant is not configured. Please set GEMINI_API_KEY in the server environment.'
            logging.warning('Missing GEMINI_API_KEY; returning user-friendly message')
            return jsonify({'reply': msg, 'error': 'missing_api_key'}), 200

        # Normalize model name
        model_name = str(GEMINI_MODEL).split('/')[-1]
        url = f"https://generativelanguage.googleapis.com/v1/models/{model_name}:generateContent?key={GEMINI_API_KEY}"
        # Modern generative API payload format
        payload = {
            'contents': [
                {
                    'role': 'user',
                    'parts': [{'text': message}]
                }
            ]
        }

        try:
            resp = requests.post(url, json=payload, timeout=15)
        except Exception as e:
            logging.error('Generative API request failed: %s', e)
            # Return a friendly assistant response instead of HTTP 502
            msg = 'AI assistant is temporarily unavailable (network error). Please try again later.'
            return jsonify({'reply': msg, 'error': 'generative_api_error', 'details': str(e)}), 200

        # Try to parse response body
        details = None
        try:
            details = resp.json()
        except Exception:
            details = resp.text

        # Handle common error cases and provide clear guidance
        if resp.status_code != 200:
            details_text = json.dumps(details) if isinstance(details, dict) else str(details)
            logging.warning('Generative API responded %s: %s', resp.status_code, details_text)
            if 'api key not valid' in details_text.lower() or 'api_key_invalid' in details_text.lower():
                msg = 'AI assistant is not available because the configured API key is invalid. Please update the server configuration.'
                logging.warning('Invalid Generative API key detected')
                return jsonify({'reply': msg, 'error': 'invalid_api_key', 'details': details}), 200

            # If model not found, try multiple fallback models with both endpoints
            if resp.status_code == 404 or 'model not found' in details_text.lower() or 'not found' in details_text.lower():
                # Try both :generateContent (new) and :generateText (old) with multiple models
                fallback_configs = [
                    ('gemini-pro', 'generateContent'),
                    ('gemini-pro', 'generateText'),
                    ('text-bison-001', 'generateContent'),
                    ('text-bison-001', 'generateText'),
                    ('text-bison@001', 'generateContent'),
                ]
                for model, endpoint in fallback_configs:
                    logging.debug('Attempting fallback: model=%s, endpoint=%s', model, endpoint)
                    fallback_url = f"https://generativelanguage.googleapis.com/v1/models/{model}:{endpoint}?key={GEMINI_API_KEY}"
                    try:
                        resp2 = requests.post(fallback_url, json=payload, timeout=15)
                    except Exception as e:
                        logging.debug('Fallback %s:%s request failed: %s', model, endpoint, e)
                        continue

                    try:
                        details2 = resp2.json()
                    except Exception:
                        details2 = resp2.text

                    if resp2.status_code == 200 and isinstance(details2, dict):
                        # Extract text from response (handle both formats)
                        reply = ''
                        candidates = details2.get('candidates') or []
                        if candidates:
                            first = candidates[0]
                            # Try modern format first (content.parts[0].text)
                            content = first.get('content', {}) if isinstance(first, dict) else {}
                            if isinstance(content, dict):
                                parts = content.get('parts') or []
                                if parts and isinstance(parts[0], dict):
                                    reply = parts[0].get('text', '')
                            # Fallback to older format
                            if not reply and isinstance(first, dict):
                                reply = first.get('content') or first.get('text') or ''
                        else:
                            reply = details2.get('output') or details2.get('content') or details2.get('text') or ''
                        if reply:
                            logging.info('Fallback model %s:%s succeeded', model, endpoint)
                            return jsonify({'reply': reply, 'note': f'Used fallback model {model}'}), 200
                    # else: continue to next config

                # All fallbacks failed
                logging.warning('Primary model %s and all fallback models failed; verify GEMINI_API_KEY and model access', model_name)
                msg = 'Configured AI model not available. Check GEMINI_API_KEY and ensure the Generative Language API is enabled in your Google Cloud project.'
                return jsonify({'reply': msg, 'error': 'model_not_found', 'details': details}), 200

            if resp.status_code == 429:
                msg = 'AI assistant is currently rate-limited. Please try again later.'
                return jsonify({'reply': msg, 'error': 'rate_limited', 'details': details}), 200
            return jsonify({'reply': 'AI assistant is temporarily unavailable.', 'error': 'generative_api_error', 'details': details}), 200

        # Extract reply from response (handles both old and new API formats)
        reply = ''
        if isinstance(details, dict):
            candidates = details.get('candidates') or []
            if candidates:
                first = candidates[0]
                if isinstance(first, dict):
                    # Try modern format first (content.parts[0].text)
                    content = first.get('content') or {}
                    if isinstance(content, dict):
                        parts = content.get('parts') or []
                        if parts and isinstance(parts[0], dict):
                            reply = parts[0].get('text') or ''
                    # Fallback to older format
                    if not reply:
                        reply = first.get('content') or first.get('text') or ''
                else:
                    reply = str(first)
            else:
                reply = details.get('output') or details.get('content') or details.get('text') or ''
        else:
            reply = str(details)

        return jsonify({'reply': reply})

    except Exception as e:
        return jsonify({
            "error": "internal_server_error",
            "details": str(e)
        }), 500
if __name__ == '__main__':
    app.run(debug=True)