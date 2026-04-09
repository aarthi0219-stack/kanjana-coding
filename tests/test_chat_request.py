import requests

BASE = 'http://127.0.0.1:5000'

s = requests.Session()
# Login as admin
r = s.post(f'{BASE}/admin/login', data={'username': 'admin', 'password': 'admin123'})
print('Login status:', r.status_code)
print('Login headers:', r.headers)
print('Login text snippet:', r.text[:200])

# Call chat
r2 = s.post(f'{BASE}/api/chat', json={'message': 'Hello from test client'})
print('Chat status:', r2.status_code)
print('Chat headers:', r2.headers)
print('Chat body:', r2.text)
