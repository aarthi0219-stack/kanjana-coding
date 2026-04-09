# Quick Reference - QR Code Document Verification System

## 🎯 What's New

### For Users:
- ✅ Upload documents (PDF, DOC, DOCX)
- ✅ Each document gets a unique QR code
- ✅ Receive email when document is verified/rejected
- ✅ View QR code in admin files page

### For Admin:
- ✅ View pending documents with QR codes
- ✅ Scan QR code or verify manually
- ✅ Add notes when approving/rejecting
- ✅ Automatic email sent to user with status

### For System:
- ✅ All verifications recorded in blockchain
- ✅ QR code contains document hash
- ✅ Supports Gmail, Outlook, Yahoo email

---

## 🔑 Key Functions Added

### In app.py:

```python
# Generate QR code from document hash
generate_qr_code(data) → returns base64 encoded PNG

# Send email verification notification
send_verification_email(email, username, filename, status, notes) → returns True/False
```

### Database Changes:

```sql
-- Added to files table:
qr_code TEXT                    -- Base64 encoded QR image
verification_token TEXT         -- For future external verification

-- Added to users table:
email TEXT                      -- For notifications
```

---

## 📋 Workflow Steps

### 1. User Registration
```
Fill Form
  ├─ Username
  ├─ Password
  ├─ Full Name
  ├─ Date of Birth
  ├─ Address
  └─ Email Address ← NEW
      ↓
Submit
  ↓
Account Created
  ↓
Login to Dashboard
```

### 2. Document Upload
```
User Dashboard
  ↓
Upload Document
  ├─ Select PDF/DOC/DOCX
  └─ Submit
      ↓
Backend Processing
  ├─ Calculate SHA256 hash
  ├─ Generate QR code from hash
  ├─ Store in database
  └─ Create blockchain entry
      ↓
Status: Pending Verification
  ↓
Admin Reviews
```

### 3. Admin Verification
```
Admin Dashboard
  ↓
View Pending Documents Card
  ├─ Document Name
  ├─ QR Code Image ← NEW
  ├─ File Hash
  ├─ Upload Date
  └─ User Name
      ↓
Add Notes (Optional)
  ↓
Click Approve or Reject
  ↓
Backend Processing
  ├─ Update Status in DB
  ├─ Create Blockchain Entry
  └─ Send Email Notification ← NEW
      ↓
Email Sent to User
  ├─ Status (Approved/Rejected)
  ├─ Notes from Admin
  └─ Timestamp
      ↓
User Receives Notification
```

---

## 🔧 Setup Checklist

### Before First Run:

- [ ] Install requirements: `pip install -r requirements.txt`
- [ ] Edit app.py (lines 27-30):
  - [ ] Set EMAIL_ADDRESS
  - [ ] Set EMAIL_PASSWORD (app password from Gmail/Outlook/Yahoo)
  - [ ] Verify SMTP_SERVER (smtp.gmail.com for Gmail)
  - [ ] Verify SMTP_PORT (587 for TLS)

### First Run:
- [ ] `python app.py`
- [ ] Database created automatically
- [ ] New tables with QR code support

### Verification:
- [ ] Register as user
- [ ] Add email during registration
- [ ] Upload document
- [ ] Login as admin (user: admin, pass: admin123)
- [ ] View pending documents with QR codes
- [ ] Verify document (approve/reject)
- [ ] Check email for notification

---

## 📧 Email Providers Quick Setup

### Gmail (Recommended for Testing):
1. Go to myaccount.google.com
2. Security → 2-Step Verification → Enable
3. Go to myaccount.google.com/apppasswords
4. Select "Mail" and "Windows Computer"
5. Copy 16-character password
6. In app.py:
   ```python
   EMAIL_ADDRESS = "your_email@gmail.com"
   EMAIL_PASSWORD = "xxxx xxxx xxxx xxxx"  # 16 chars (with/without spaces)
   SMTP_SERVER = "smtp.gmail.com"
   SMTP_PORT = 587
   ```

### Outlook/Hotmail:
```python
EMAIL_ADDRESS = "your_email@outlook.com"
EMAIL_PASSWORD = "your_password"
SMTP_SERVER = "smtp-mail.outlook.com"
SMTP_PORT = 587
```

### Yahoo:
```python
EMAIL_ADDRESS = "your_email@yahoo.com"
EMAIL_PASSWORD = "your_app_password"  # Generate from Yahoo settings
SMTP_SERVER = "smtp.mail.yahoo.com"
SMTP_PORT = 587
```

---

## 📊 File Structure

```
certificates-blockchain/
├── app.py                          ← UPDATED
├── requirements.txt                ← NEW
├── SETUP_GUIDE.md                 ← NEW
├── IMPLEMENTATION_SUMMARY.md       ← NEW
├── QUICK_REFERENCE.md            ← THIS FILE
├── templates/
│   ├── admin_dashboard.html       ← UPDATED (QR code card view)
│   ├── admin_files.html           ← UPDATED (QR code modal)
│   ├── register.html              ← UPDATED (email field)
│   └── [other templates unchanged]
├── uploads/                        (Document storage)
└── database.db                     (Auto-created on first run)
```

---

## 🚀 Running the System

```bash
# 1. Navigate to project directory
cd c:\Users\A\Downloads\certificates-blockchain\certificates-blockchain

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure email in app.py (lines 27-30)
# Edit these lines with your email credentials

# 4. Run the application
python app.py

# 5. Open in browser
# User Registration: http://localhost:5000/register
# User Login: http://localhost:5000/login
# Admin Login: http://localhost:5000/admin/login
```

---

## 🎨 UI Changes

### Admin Dashboard (Redesigned):
- **Old:** Table format for pending documents
- **New:** Card grid layout with integrated QR codes
- **Benefit:** Better visibility, easy to scan QR codes

### Admin Files Page (Enhanced):
- **Old:** No QR codes visible
- **New:** QR code column with clickable modal
- **Benefit:** Quick QR code preview without leaving page

### Registration Form (Updated):
- **Old:** Username, Password, Name, DOB, Address
- **New:** + Email field
- **Benefit:** Email required for verification notifications

---

## 🔍 Testing QR Codes

1. Login as admin or user
2. Upload document
3. View in Admin Files page
4. Click QR code icon → Modal opens
5. Use phone camera or QR scanner
6. Should scan to document hash (40-char hex string)

**Example QR contains:**
```
a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t
```

---

## 📞 Support

**Email Not Sending?**
- Check terminal for error message
- Verify EMAIL_ADDRESS and EMAIL_PASSWORD
- For Gmail: ensure 16-char app password (not regular password)
- Check firewall isn't blocking port 587

**QR Code Not Showing?**
- Open browser console (F12)
- Check for JavaScript errors
- Verify `qrcode` library installed: `pip list | grep qrcode`

**Database Issues?**
- Delete `database.db` file
- Restart application
- New database will be created automatically

---

## 💡 Tips & Tricks

1. **Batch Verification:** Admin can verify multiple documents at once
2. **Notes Field:** Keep notes under 500 characters for email readability
3. **QR Scanning:** Works with any QR code scanner on smartphone
4. **Blockchain:** Every action is logged and immutable
5. **Email History:** Keep record of sent emails for audit trail

---

**Last Updated:** February 15, 2026
**System Version:** 1.0.0
**Status:** ✅ Ready to Use
