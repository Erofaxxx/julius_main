"""
Simple API test script
"""
import requests
import json

BASE_URL = "http://localhost:8000"


def test_health():
    """Test health endpoint"""
    print("\n=== Testing Health Endpoint ===")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.status_code == 200


def test_register():
    """Test user registration"""
    print("\n=== Testing Registration ===")
    data = {
        "email": "testuser@example.com",
        "username": "testuser",
        "password": "test123456"
    }
    response = requests.post(f"{BASE_URL}/api/auth/register", json=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.status_code == 200


def test_login():
    """Test user login"""
    print("\n=== Testing Login ===")
    data = {
        "email": "testuser@example.com",
        "password": "test123456"
    }
    response = requests.post(f"{BASE_URL}/api/auth/login", json=data)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {result}")

    if response.status_code == 200:
        return result.get("access_token")
    return None


def test_get_me(token):
    """Test get current user"""
    print("\n=== Testing Get Current User ===")
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/api/auth/me", headers=headers)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.status_code == 200


def test_upload_csv(token):
    """Test CSV upload"""
    print("\n=== Testing CSV Upload ===")

    # Create a simple test CSV
    csv_content = """name,age,city,salary
John,30,New York,50000
Jane,25,Los Angeles,60000
Bob,35,Chicago,55000
Alice,28,Houston,58000
Charlie,32,Phoenix,52000
"""

    files = {
        'file': ('test_data.csv', csv_content, 'text/csv')
    }
    headers = {"Authorization": f"Bearer {token}"}

    response = requests.post(f"{BASE_URL}/api/files/upload", files=files, headers=headers)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {json.dumps(result, indent=2)}")

    if response.status_code == 200:
        return result.get("id")
    return None


def test_create_chat(token, file_id):
    """Test chat creation"""
    print("\n=== Testing Chat Creation ===")
    data = {
        "csv_file_id": file_id,
        "title": "Test Analysis"
    }
    headers = {"Authorization": f"Bearer {token}"}

    response = requests.post(f"{BASE_URL}/api/chats/", json=data, headers=headers)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {json.dumps(result, indent=2)}")

    if response.status_code == 200:
        return result.get("id")
    return None


def test_analysis(token, chat_id):
    """Test analysis request"""
    print("\n=== Testing Analysis ===")
    data = {
        "chat_id": chat_id,
        "message": "Show me the average salary by city and create a bar chart"
    }
    headers = {"Authorization": f"Bearer {token}"}

    response = requests.post(f"{BASE_URL}/api/chats/analyze", json=data, headers=headers)
    print(f"Status: {response.status_code}")
    result = response.json()

    # Print analysis
    print(f"\nAnalysis: {result.get('analysis', 'N/A')}")
    print(f"\nCode:\n{result.get('code', 'N/A')}")

    if result.get('execution_result'):
        exec_result = result['execution_result']
        print(f"\nExecution Success: {exec_result.get('success')}")
        print(f"Output:\n{exec_result.get('output', 'N/A')}")

        if not exec_result.get('success'):
            print(f"Error: {result.get('error', 'N/A')}")

    if result.get('visualizations'):
        print(f"\nVisualizations: {len(result['visualizations'])} generated")

    return response.status_code == 200


def run_all_tests():
    """Run all tests"""
    print("=" * 50)
    print("Julius AI CSV Agent - API Tests")
    print("=" * 50)

    # Test health
    if not test_health():
        print("\n❌ Health check failed!")
        return

    # Test registration (may fail if user exists)
    test_register()

    # Test login
    token = test_login()
    if not token:
        print("\n❌ Login failed!")
        return

    print(f"\n✅ Got access token: {token[:20]}...")

    # Test get current user
    if not test_get_me(token):
        print("\n❌ Get current user failed!")
        return

    # Test file upload
    file_id = test_upload_csv(token)
    if not file_id:
        print("\n❌ File upload failed!")
        return

    print(f"\n✅ File uploaded with ID: {file_id}")

    # Test chat creation
    chat_id = test_create_chat(token, file_id)
    if not chat_id:
        print("\n❌ Chat creation failed!")
        return

    print(f"\n✅ Chat created with ID: {chat_id}")

    # Test analysis
    if not test_analysis(token, chat_id):
        print("\n❌ Analysis failed!")
        return

    print("\n" + "=" * 50)
    print("✅ All tests completed!")
    print("=" * 50)


if __name__ == "__main__":
    run_all_tests()
