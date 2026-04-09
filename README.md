# 📋 Blockchain Certificate System with QR Code Verification

A Flask-based document verification system with blockchain integration, QR code generation, and automated email notifications.

## 🎯 Features

### ✅ Core Features
- **Document Upload** - Users can upload PDF, DOC, DOCX files
- **QR Code Generation** - Automatic QR code creation for each document
- **Admin Verification** - Admin approval/rejection with optional notes
- **Email Notifications** - Automatic emails sent to users on verification
- **Blockchain Logging** - All actions recorded on immutable blockchain
- **User Dashboard** - Track document status in real-time

### 🆕 New Features (This Version)
- **QR Code Display** - Visual QR codes in admin dashboard
- **Email Support** - Gmail, Outlook, Yahoo integration
- **Card-based UI** - Improved admin dashboard layout
- **QR Modal Viewer** - Clickable QR codes in files page
- **Verification Notes** - Admin can add notes during verification

---

## 📊 System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      User Interfaces                            │
├─────────────────────────────────────────────────────────────────┤
│  User Dashboard  │  Admin Dashboard  │  Admin Files View       │
│   - Upload       │   - Pending Files │  - All Documents       │
│   - Track Files  │   - QR Codes      │  - QR Modal            │
│   - View Status  │   - Verify        │  - Download            │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    Flask Application                            │
├─────────────────────────────────────────────────────────────────┤
│  Routes                  Functions              Libraries       │
│  /upload         →  upload_file()    →  werkzeug (files)      │
│  /admin/verify   →  verify_file()    →  qrcode (QR)           │
│  /admin/files    →  view_all_files() →  smtplib (email)       │
│  /admin/dash     →  admin_dashboard()→  sqlite3 (database)    │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    Data Processing                              │
├─────────────────────────────────────────────────────────────────┤
│  File Hashing (SHA256) → QR Code Generation → Database Storage │
│         ↓                      ↓                      ↓         │
│    Unique Hash           Base64 QR Image      Blockchain Entry │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                 Database & External Services                    │
├─────────────────────────────────────────────────────────────────┤
│  SQLite Database        Blockchain          Email Server       │
│  - Users                - Transactions       - SMTP (TLS)      │
│  - Files (+ QR codes)   - Immutable Record   - Notifications   │
│  - Verification Log     - Hash Proofs        - Approval/Reject │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Workflow Diagram

```
USER PERSPECTIVE:
┌─────────────┐    ┌──────────────┐    ┌─────────────────┐
│ 1. Register │───▶│ 2. Login     │───▶│ 3. Upload Doc   │
│ + Email     │    │              │    │ + View Status   │
└─────────────┘    └──────────────┘    └─────────────────┘
                                               │
                                               ▼
┌──────────────────────────────────────────────────────────┐
│          Waiting for Admin Verification                  │
│   Status: PENDING (Email will notify on completion)      │
└──────────────────────────────────────────────────────────┘
                          │
                          ▼
┌──────────────────────────────────────────────────────────┐
│              Receive Verification Email                  │
│   APPROVED ✓  or  REJECTED ✗                            │
│   + Admin Notes (if any)                                │
└──────────────────────────────────────────────────────────┘

ADMIN PERSPECTIVE:
┌──────────────┐    ┌─────────────────────┐    ┌────────────────┐
│ 1. Login     │───▶│ 2. View Pending     │───▶│ 3. See QR Code │
│ (Admin)      │    │ Documents with QR   │    │ + View Hash    │
└──────────────┘    └─────────────────────┘    └────────────────┘
                                                        │
                                                        ▼
                                    ┌───────────────────────────┐
                                    │ 4. Add Notes (Optional)   │
                                    │    Click Approve/Reject   │
                                    └───────────────────────────┘
                                                        │
                                    ┌───────────────────┴─────────────┐
                                    ▼                               ▼
                          ┌──────────────────┐      ┌──────────────────┐
                          │ 5A. APPROVE      │      │ 5B. REJECT       │
                          │ Send Email ✓     │      │ Send Email ✗     │
                          └──────────────────┘      └──────────────────┘
```

---

## 📦 Installation

### Prerequisites
- Python 3.6+
- pip (Python package manager)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Configure Email (IMPORTANT)
Edit `app.py` lines 27-30:

**For Gmail:**
```python
EMAIL_ADDRESS = "your_email@gmail.com"
EMAIL_PASSWORD = "your_16_char_app_password"  # Get from Gmail App Passwords
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
```

**For Outlook:**
```python
EMAIL_ADDRESS = "your_email@outlook.com"
EMAIL_PASSWORD = "your_password"
SMTP_SERVER = "smtp-mail.outlook.com"
SMTP_PORT = 587
```

See [SETUP_GUIDE.md](SETUP_GUIDE.md) for detailed email setup instructions.

### Step 3: Run Application
```bash
python app.py
```

### Step 4: Access System
- **User**: http://localhost:5000
- **Admin**: http://localhost:5000/admin/login
  - Username: `admin`
  - Password: `admin123`

---

## 📝 Usage Guide

### For Users

#### 1. Register
```
1. Go to http://localhost:5000/register
2. Fill in:
   - Username (unique)
   - Password
   - Full Name
   - Date of Birth
   - Address
   - Email (required for notifications)
3. Click "Register Now"
```

#### 2. Upload Document
```
1. Login to user dashboard
2. Click "Upload Document"
3. Select PDF/DOC/DOCX file
4. Click "Upload Document"
5. System generates QR code automatically
6. Status shows "Pending Verification"
```

#### 3. Track Verification
```
1. Check documents table on dashboard
2. Status shows:
   - Pending Verification (waiting for admin)
   - Verified (approved by admin)
   - Rejected (rejected by admin)
3. Receive email when status changes
```

### For Admins

#### 1. Login
```
Go to http://localhost:5000/admin/login
Username: admin
Password: admin123
```

#### 2. View Pending Documents
```
Admin Dashboard shows:
- Document name
- QR Code (scannable)
- File hash
- Upload date
- User who uploaded
```

#### 3. Verify Documents
```
For each document:
1. (Optional) Scan QR code to verify authenticity
2. (Optional) Add verification notes
3. Click "Approve" ✓ or "Reject" ✗
4. System sends email to user
5. Document status updated
```

#### 4. View All Files
```
Admin Files page shows:
- All uploaded documents
- Verification status
- QR code viewer (click icon)
- Download option
```

---

## 🗄️ Database Schema

### Users Table
```sql
id              INTEGER PRIMARY KEY
username        TEXT UNIQUE
password        TEXT
name            TEXT
dob             TEXT
address         TEXT
email           TEXT         ← NEW
user_type       TEXT (user/admin)
```

### Files Table
```sql
id                  INTEGER PRIMARY KEY
user_id             INTEGER (Foreign Key)
file_hash           TEXT (SHA256)
file_name           TEXT (secure)
original_filename   TEXT (display)
upload_date         TIMESTAMP
verified            INTEGER (0=pending, 1=approved, -1=rejected)
verified_by         INTEGER (Foreign Key - admin who verified)
verification_date   TIMESTAMP
verification_notes  TEXT
qr_code             TEXT        ← NEW (base64 encoded PNG)
verification_token  TEXT        ← NEW (future use)
```

---

## 🔐 Security Features

✅ **Implemented**
- SHA256 file hashing
- TLS encryption for email (port 587)
- Login authentication
- Role-based access (user/admin)
- Blockchain immutable logging
- QR codes with hash-only content (no sensitive data)
- File type validation

⚠️ **Recommendations for Production**
- Use environment variables for credentials
- Enable HTTPS
- Implement password hashing (bcrypt)
- Use stronger admin credentials
- Add rate limiting
- Enable CSRF protection
- Validate file signatures
- Implement audit logging

---

## 📧 Email Configuration Details

### Gmail Setup
1. Enable 2-Factor Authentication: https://myaccount.google.com/security
2. Generate App Password: https://myaccount.google.com/apppasswords
3. Copy 16-character password
4. Update app.py with credentials

### Outlook Setup
- Use your email and password
- Server: smtp-mail.outlook.com
- Port: 587

### Yahoo Setup
- Generate app password from Yahoo Account Settings
- Server: smtp.mail.yahoo.com
- Port: 587

### Custom SMTP
```python
EMAIL_ADDRESS = "your_email@domain.com"
EMAIL_PASSWORD = "your_password"
SMTP_SERVER = "mail.yourdomain.com"
SMTP_PORT = 587
```

---

## 🧪 Testing Checklist

- [ ] User can register with email
- [ ] User can login
- [ ] User can upload PDF/DOC/DOCX
- [ ] Document gets QR code
- [ ] Admin can login
- [ ] Admin sees pending documents
- [ ] Admin can see QR code on dashboard
- [ ] Admin can scan QR code (contains file hash)
- [ ] Admin can verify with notes
- [ ] Email sent to user (check spam folder)
- [ ] Document status updated
- [ ] Admin files page shows all documents
- [ ] Can click QR in files page
- [ ] Modal opens showing QR code
- [ ] Blockchain shows transactions

---

## 📂 File Structure

```
certificates-blockchain/
├── app.py                          Main application (UPDATED)
├── requirements.txt                Dependencies list (NEW)
├── database.db                     SQLite database (auto-created)
│
├── templates/
│   ├── base.html                   Base template
│   ├── home.html                   Home page
│   ├── login.html                  User login
│   ├── register.html               Registration (UPDATED - email field)
│   ├── user_dashboard.html         User dashboard
│   ├── admin_login.html            Admin login
│   ├── admin_dashboard.html        Admin dashboard (UPDATED - QR codes)
│   ├── admin_files.html            Admin files (UPDATED - QR modal)
│   ├── certificate_check.html
│   ├── certificate_result.html
│   ├── transactions.html
│   ├── view_all_files.html
│   ├── view_all_images.html
│   ├── view_all_royalty.html
│   └── view_all_transactions.html
│
├── uploads/                        Document storage
│   └── [uploaded documents]
│
├── Documentation/
│   ├── README.md                   This file
│   ├── SETUP_GUIDE.md              Setup instructions
│   ├── QUICK_REFERENCE.md          Quick start guide
│   ├── MIGRATION_GUIDE.md          Upgrade existing system
│   └── IMPLEMENTATION_SUMMARY.md   Detailed changes
```

---

## 🚀 Deployment Considerations

### Local Development
```bash
python app.py
# Development server runs on http://localhost:5000
```

### Production Deployment
1. Set `debug=False` in app.py
2. Use production WSGI server (Gunicorn, uWSGI)
3. Set environment variables for credentials
4. Use HTTPS with SSL certificates
5. Configure firewall for ports 80/443
6. Set up automated backups
7. Configure email credentials in environment
8. Enable logging for auditing

---

## 🐛 Troubleshooting

### Application Won't Start
```
pip install -r requirements.txt
python app.py
```

### Email Not Sending
1. Check EMAIL_ADDRESS and EMAIL_PASSWORD in app.py
2. Verify SMTP server and port
3. For Gmail: ensure 16-char app password (not regular password)
4. Check firewall isn't blocking port 587
5. Look for error messages in terminal

### QR Code Not Displaying
```bash
pip install qrcode[pil]
# or
pip install Pillow
```

### Database Errors
```bash
# Delete old database and let system recreate it
del database.db
python app.py
```

### Port Already in Use
```bash
# Change port in app.py:
# app.run(debug=True, port=5001)
```

---

## 📚 Additional Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [QR Code Library](https://github.com/lincolnloop/python-qrcode)
- [Blockchain Basics](https://en.wikipedia.org/wiki/Blockchain)
- [SMTP Protocol](https://tools.ietf.org/html/rfc5321)

---

## 📄 License

This project uses open-source libraries:
- Flask (BSD License)
- qrcode (BSD License)
- Pillow (HPND License)

---

## 🤝 Support

For issues or questions:
1. Check [SETUP_GUIDE.md](SETUP_GUIDE.md)
2. Review [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
3. See [MIGRATION_GUIDE.md](MIGRATION_GUIDE.md) for upgrades
4. Check terminal for error messages
5. Review [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)

---

## ✅ Version History

### Version 1.0.0 (Current)
- ✅ QR code generation for documents
- ✅ Email notifications on verification
- ✅ Admin dashboard with QR display
- ✅ Admin files page with QR viewer
- ✅ User registration with email
- ✅ Blockchain integration
- ✅ Automatic document hashing

### Future Enhancements
- [ ] Two-factor authentication
- [ ] Document comparison
- [ ] Advanced analytics
- [ ] API endpoints
- [ ] Mobile app
- [ ] Document versioning
- [ ] Signature verification

---

## 📅 Last Updated

February 15, 2026

**System Status:** ✅ Production Ready

---

**Made with ❤️ for secure document verification**
