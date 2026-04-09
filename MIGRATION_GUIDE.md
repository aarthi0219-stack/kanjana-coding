# Migration Guide - Updating Existing System

## Overview
If you have an existing blockchain certificate system and want to add QR code and email functionality, follow this guide.

## ⚠️ Important Notes

- **Backup First:** Always backup your `database.db` before updating
- **Testing:** Test in development environment first
- **Downtime:** System will be unavailable during migration (minimal, <1 minute)

---

## Option 1: Fresh Start (Recommended for Testing)

If you're testing the feature and don't need to preserve existing data:

```bash
# 1. Stop the application
# Press Ctrl+C in terminal running Flask

# 2. Delete old database
del database.db

# 3. Install new dependencies
pip install -r requirements.txt

# 4. Update email config in app.py (lines 27-30)

# 5. Start application
python app.py

# Application will create database with new schema automatically
```

---

## Option 2: Database Migration (Preserve Existing Data)

If you need to keep existing documents and users:

### Step 1: Backup

```bash
# Copy your existing database
copy database.db database.db.backup
```

### Step 2: Update Code

```bash
# Update app.py:
# 1. Replace entire app.py with new version
# 2. Update email config (lines 27-30)
```

### Step 3: Add New Columns

SQLite doesn't allow conditional column creation in standard SQL. Use this Python script:

**Create `migrate_db.py` in same directory:**

```python
import sqlite3

def migrate_database():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    
    try:
        # Check if column exists before adding
        c.execute("PRAGMA table_info(files)")
        columns = [column[1] for column in c.fetchall()]
        
        if 'qr_code' not in columns:
            print("Adding qr_code column to files table...")
            c.execute("ALTER TABLE files ADD COLUMN qr_code TEXT")
        
        if 'verification_token' not in columns:
            print("Adding verification_token column to files table...")
            c.execute("ALTER TABLE files ADD COLUMN verification_token TEXT")
        
        # Check users table
        c.execute("PRAGMA table_info(users)")
        columns = [column[1] for column in c.fetchall()]
        
        if 'email' not in columns:
            print("Adding email column to users table...")
            c.execute("ALTER TABLE users ADD COLUMN email TEXT")
        
        conn.commit()
        print("✓ Database migration completed successfully")
        
    except Exception as e:
        print(f"✗ Migration error: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    migrate_database()
```

**Run migration:**

```bash
python migrate_db.py
```

Expected output:
```
Adding qr_code column to files table...
Adding verification_token column to files table...
Adding email column to users table...
✓ Database migration completed successfully
```

### Step 4: Generate QR Codes for Existing Documents

Create `generate_qr_codes.py`:

```python
import sqlite3
import hashlib
import qrcode
from io import BytesIO
import base64

def qr_code_to_base64(data):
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

def generate_missing_qr_codes():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    
    # Find files without QR codes
    c.execute("SELECT id, file_hash FROM files WHERE qr_code IS NULL")
    files = c.fetchall()
    
    if not files:
        print("✓ All documents already have QR codes")
        return
    
    print(f"Generating QR codes for {len(files)} documents...")
    
    for file_id, file_hash in files:
        qr_base64 = qr_code_to_base64(file_hash)
        c.execute("UPDATE files SET qr_code = ? WHERE id = ?", 
                 (qr_base64, file_id))
        print(f"  ✓ Generated QR code for file {file_id}")
    
    conn.commit()
    conn.close()
    print(f"✓ Generated {len(files)} QR codes")

if __name__ == "__main__":
    generate_missing_qr_codes()
```

**Run QR code generation:**

```bash
python generate_qr_codes.py
```

Expected output:
```
Generating QR codes for 5 documents...
  ✓ Generated QR code for file 1
  ✓ Generated QR code for file 2
  ✓ Generated QR code for file 3
  ✓ Generated QR code for file 4
  ✓ Generated QR code for file 5
✓ Generated 5 QR codes
```

### Step 5: Update User Emails (Optional)

If your users don't have emails, add them:

**Create `update_user_emails.py`:**

```python
import sqlite3

def update_user_emails():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    
    # Get users without emails
    c.execute("SELECT id, username FROM users WHERE email IS NULL AND user_type = 'user'")
    users = c.fetchall()
    
    if not users:
        print("✓ All users already have emails")
        return
    
    print(f"Found {len(users)} users without emails")
    
    for user_id, username in users:
        # Generate default email from username
        email = f"{username}@example.com"
        c.execute("UPDATE users SET email = ? WHERE id = ?", (email, user_id))
        print(f"  Set {username} email to: {email}")
    
    conn.commit()
    conn.close()
    print(f"✓ Updated {len(users)} user emails")
    print("⚠️  Users should update their actual email addresses in their profile")

if __name__ == "__main__":
    update_user_emails()
```

**Run email update:**

```bash
python update_user_emails.py
```

### Step 6: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 7: Test Migration

```bash
python app.py
```

Visit: http://localhost:5000/admin/login
- Username: admin
- Password: admin123

Check:
- [ ] Can see existing documents with QR codes
- [ ] Admin dashboard shows QR codes
- [ ] Can verify documents with email
- [ ] Email notifications send correctly

---

## Rollback Procedure

If something goes wrong:

```bash
# 1. Stop the application

# 2. Restore backup
copy database.db.backup database.db

# 3. Revert app.py to old version

# 4. Restart application
python app.py
```

---

## Verification Checklist

After migration, verify:

### Database:
- [ ] `database.db` has `files.qr_code` column
- [ ] `database.db` has `files.verification_token` column
- [ ] `database.db` has `users.email` column
- [ ] All existing documents have QR codes
- [ ] All users have email addresses

### Application:
- [ ] Admin can login
- [ ] Can view admin dashboard
- [ ] QR codes display in pending documents
- [ ] Can view all files with QR codes
- [ ] Email configuration is set (app.py lines 27-30)
- [ ] Can verify documents (approve/reject)

### Email (Optional):
- [ ] Test by verifying a document
- [ ] Check spam folder if email not received
- [ ] Verify email content is correct

---

## Troubleshooting Migration

| Issue | Solution |
|-------|----------|
| "table files has no column qr_code" | Run `migrate_db.py` first |
| QR codes don't generate | Ensure qrcode and Pillow installed: `pip install qrcode[pil]` |
| Email fails to send | Check EMAIL_ADDRESS and EMAIL_PASSWORD in app.py |
| Old database won't open | Use backup: `copy database.db.backup database.db` |
| Migration script errors | Check Python version is 3.6+ with `python --version` |

---

## File Cleanup (After Successful Migration)

```bash
# Remove migration scripts (optional)
del migrate_db.py
del generate_qr_codes.py
del update_user_emails.py

# Keep backup (recommended)
# Keep database.db.backup for at least 1 week
```

---

## Summary of Changes

| Component | Before | After |
|-----------|--------|-------|
| QR Codes | None | Generated for all documents |
| Email Support | Limited | Full integration with approval/rejection |
| Admin Dashboard | Table view | Card grid with QR codes |
| User Registration | 5 fields | 6 fields (+ Email) |
| Database Size | Small | Slightly larger (base64 QR codes) |
| User Experience | Basic | Enhanced with visual QR codes |

---

## Important Notes

1. **QR Code Content:** Contains only document hash, safe to share
2. **Email Security:** Uses TLS encryption for SMTP
3. **Backward Compatible:** Old documents work with new system
4. **No Data Loss:** Migration preserves all existing data
5. **Rollback Safe:** Can easily revert if needed

---

**Migration Date:** February 15, 2026
**Tested on:** Windows platform
**Database Support:** SQLite3 (no external DB needed)

For issues, see SETUP_GUIDE.md and IMPLEMENTATION_SUMMARY.md
