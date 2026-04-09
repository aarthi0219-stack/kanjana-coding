import requests
import json

# Test admin login and dashboard access
base_url = "http://localhost:5000"

# Create a session to maintain cookies
session = requests.Session()

print("Testing admin login...")

# Test admin login
login_data = {
    'username': 'admin',
    'password': 'admin123'
}

response = session.post(f"{base_url}/admin/login", data=login_data)
print(f"Login response status: {response.status_code}")
print(f"Login response URL: {response.url}")

if "dashboard" in response.url:
    print("✅ Admin login successful")

    # Test dashboard access
    dashboard_response = session.get(f"{base_url}/admin/dashboard")
    print(f"Dashboard response status: {dashboard_response.status_code}")

    if dashboard_response.status_code == 200:
        print("✅ Admin dashboard accessible")
        # Check if pending files are mentioned in the HTML
        if "review2.pdf" in dashboard_response.text:
            print("✅ Pending file found in dashboard HTML")
        else:
            print("❌ Pending file NOT found in dashboard HTML")
            print("Checking if 'No pending verifications' is shown...")
            if "No pending verifications" in dashboard_response.text:
                print("❌ Dashboard shows 'No pending verifications'")
            else:
                print("❓ Dashboard content unclear")
    else:
        print("❌ Admin dashboard not accessible")
else:
    print("❌ Admin login failed")
    print(f"Response content: {response.text[:500]}")