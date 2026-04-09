# Blockchain Certificate System - Setup Guide

## Features Implemented

### 1. **User Document Upload with QR Code Generation**
- Users can upload documents (PDF, DOC, DOCX)
- Each uploaded document generates a unique QR code based on its file hash
- QR codes are stored in the database for later verification

### 2. **Admin Dashboard with QR Code Display**
- Admin can view all pending documents in a card-based layout
- Each card displays:
  - Document name and metadata
  - File hash
  - QR code image (scannable)
  - Verification form with notes field
- Admin can approve or reject documents with optional notes

### 3. **Admin Files Page with QR Code Viewer**
- View all uploaded files in a table format
- Click on QR code icon to view the code in a modal
- Track document verification status (Pending/Verified/Rejected)

### 4. **Email Verification Notification**
- Automatic email sent to user when document is verified
- Separate templates for approval and rejection
- Includes verification notes in the email

## Email Configuration Instructions

### For Gmail:

1. **Enable 2-Factor Authentication:**
   - Go to myaccount.google.com
   - Click "Security" in the left menu
   - Enable 2-Step Verification

2. **Generate App Password:**
   - Go to https://myaccount.google.com/apppasswords
   - Select "Mail" and "Windows Computer"
   - Google will generate a 16-character password
   - Copy this password

3. **Update app.py:**
   ```python
   EMAIL_ADDRESS = "your_email@gmail.com"
   EMAIL_PASSWORD = "your_16_char_app_password"  # From step 2
   SMTP_SERVER = "smtp.gmail.com"
   SMTP_PORT = 587
   ```

### For Other Email Providers:

**Outlook/Hotmail:**
```python
EMAIL_ADDRESS = "your_email@outlook.com"
EMAIL_PASSWORD = "your_password"
SMTP_SERVER = "smtp-mail.outlook.com"
SMTP_PORT = 587
```

**Yahoo:**
```python
EMAIL_ADDRESS = "your_email@yahoo.com"
EMAIL_PASSWORD = "your_app_password"  # Generate from Yahoo Account Settings
SMTP_SERVER = "smtp.mail.yahoo.com"
SMTP_PORT = 587
```

## Installation

```bash
pip install -r requirements.txt
```

## Database Schema Changes

The `files` table now includes:
- `qr_code` - Base64 encoded QR code image
- `verification_token` - Optional token for external verification
- `email` field added to `users` table for notifications

## Usage Flow

1. **User Registration:**
   - User enters email during registration
   - Email is required for receiving verification notifications

2. **Document Upload:**
   - User uploads document
   - System generates SHA256 hash
   - QR code is generated from the hash
   - Document marked as "Pending Verification"

3. **Admin Verification:**
   - Admin views pending documents with QR codes
   - Admin can scan QR or verify manually
   - Admin adds notes and approves/rejects
   - System sends email notification to user

4. **User Notification:**
   - User receives email with verification status
   - Email includes any notes from admin
   - Document status updated in user dashboard

## QR Code Content

The QR code contains the document's SHA256 file hash, enabling:
- Document verification through QR scan
- Blockchain integration
- Public verification without exposing document

## API Endpoints

- `POST /upload` - Upload document
- `POST /admin/verify` - Verify document (approve/reject)
- `GET /admin/dashboard` - View pending verifications
- `GET /admin/files` - View all files with QR codes

## Important Notes

⚠️ **Security:**
- Change `ADMIN_PASSWORD` in production
- Store email credentials in environment variables (not hardcoded)
- Use SSL/TLS for email transmission (already configured)

⚠️ **Email Testing:**
- If email fails silently, check:
  - SMTP credentials are correct
  - 2FA is enabled (Gmail)
  - Check app error logs in terminal
  - Firewall may block SMTP port 587

## Troubleshooting

**Email not sending:**
- Check the terminal for error messages
- Verify SMTP settings in app.py
- Ensure user email is valid
- For Gmail: verify app password is 16 characters (with spaces, no hyphens)

**QR Code not displaying:**
- Check browser console for errors
- Verify qrcode and Pillow libraries are installed
- Ensure database has qr_code field

**Database errors:**
- Delete old database.db file
- System will recreate schema on next startup
