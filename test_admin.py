import sqlite3

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# Simulate admin dashboard query
conn = get_db_connection()

# Get pending verifications with QR codes
pending_files = conn.execute('''
    SELECT f.id, f.original_filename, u.username, f.upload_date, f.qr_code, f.file_hash
    FROM files f JOIN users u ON f.user_id = u.id
    WHERE f.verified = 0
''').fetchall()

print(f"Pending files found: {len(pending_files)}")

for file in pending_files:
    print(f"File ID: {file['id']}")
    print(f"Filename: {file['original_filename']}")
    print(f"Username: {file['username']}")
    print(f"Upload Date: {file['upload_date']}")
    print(f"File Hash: {file['file_hash'][:20]}...")
    print(f"QR Code exists: {'Yes' if file['qr_code'] else 'No'}")
    if file['qr_code']:
        print(f"QR Code length: {len(file['qr_code'])}")
        print(f"QR Code starts with: {file['qr_code'][:50]}...")
    print("---")

# Get all users
users = conn.execute('SELECT id, username, name FROM users WHERE user_type = "user"').fetchall()
print(f"Users found: {len(users)}")

for user in users:
    print(f"User: {user['username']} ({user['name']})")

conn.close()