import sqlite3

conn = sqlite3.connect('database.db')
c = conn.cursor()

# Check files
c.execute('SELECT COUNT(*) FROM files')
total_files = c.fetchone()[0]
print(f"Total files in database: {total_files}")

c.execute('SELECT COUNT(*) FROM files WHERE verified = 0')
pending_files = c.fetchone()[0]
print(f"Pending files: {pending_files}")

# Check users
c.execute('SELECT COUNT(*) FROM users WHERE user_type = "user"')
users = c.fetchone()[0]
print(f"Registered users: {users}")

# Check if admin exists
c.execute('SELECT COUNT(*) FROM users WHERE user_type = "admin"')
admins = c.fetchone()[0]
print(f"Admin users: {admins}")

# Show recent files if any
if total_files > 0:
    print("\nRecent files:")
    c.execute('SELECT f.id, f.original_filename, u.username, f.upload_date, f.verified FROM files f JOIN users u ON f.user_id = u.id ORDER BY f.upload_date DESC LIMIT 5')
    files = c.fetchall()
    for file in files:
        status = "Pending" if file[4] == 0 else ("Verified" if file[4] == 1 else "Rejected")
        print(f"  ID: {file[0]}, File: {file[1]}, User: {file[2]}, Date: {file[3]}, Status: {status}")

conn.close()