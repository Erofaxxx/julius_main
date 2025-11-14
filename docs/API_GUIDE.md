# API Guide - Julius AI CSV Agent

## Base URL

```
http://localhost:8000  (Development)
https://api.yourdomain.com  (Production)
```

## Authentication

All endpoints except `/api/auth/*` require authentication using JWT Bearer token.

**Header format:**
```
Authorization: Bearer <your_access_token>
```

---

## Quick Start Example

### 1. Register a user

```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "myusername",
    "password": "securepassword123"
  }'
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "myusername",
  "is_active": true,
  "created_at": "2024-01-15T10:30:00"
}
```

### 2. Login

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepassword123"
  }'
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Save this token!** You'll need it for all subsequent requests.

### 3. Upload a CSV file

```bash
curl -X POST "http://localhost:8000/api/files/upload" \
  -H "Authorization: Bearer <your_token>" \
  -F "file=@/path/to/your/data.csv"
```

**Response:**
```json
{
  "id": 1,
  "filename": "abc123.csv",
  "original_filename": "data.csv",
  "file_size": 12345,
  "columns": [
    {
      "name": "name",
      "dtype": "object",
      "non_null_count": 100,
      "null_count": 0,
      "unique_count": 95
    },
    {
      "name": "age",
      "dtype": "int64",
      "non_null_count": 100,
      "null_count": 0,
      "unique_count": 30,
      "min": 18,
      "max": 65,
      "mean": 35.5
    }
  ],
  "row_count": 100,
  "preview_data": [
    {"name": "John", "age": 30, "city": "New York"},
    {"name": "Jane", "age": 25, "city": "LA"},
    ...
  ],
  "created_at": "2024-01-15T10:35:00"
}
```

### 4. Create a chat session

```bash
curl -X POST "http://localhost:8000/api/chats/" \
  -H "Authorization: Bearer <your_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "csv_file_id": 1,
    "title": "Sales Analysis Q1"
  }'
```

**Response:**
```json
{
  "id": 1,
  "csv_file_id": 1,
  "title": "Sales Analysis Q1",
  "created_at": "2024-01-15T10:40:00",
  "updated_at": "2024-01-15T10:40:00"
}
```

### 5. Send analysis request

```bash
curl -X POST "http://localhost:8000/api/chats/analyze" \
  -H "Authorization: Bearer <your_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "chat_id": 1,
    "message": "Show me the average age by city and create a bar chart"
  }'
```

**Response:**
```json
{
  "message_id": 2,
  "analysis": "I'll analyze the average age by city and create a visualization...",
  "code": "import pandas as pd\nimport matplotlib.pyplot as plt\n\n# Calculate average age by city\navg_age = df_0.groupby('city')['age'].mean().sort_values(ascending=False)\n\n# Create bar chart\nplt.figure(figsize=(10, 6))\navg_age.plot(kind='bar', color='skyblue')\nplt.title('Average Age by City')\nplt.xlabel('City')\nplt.ylabel('Average Age')\nplt.tight_layout()\nplt.savefig('/tmp/output_avg_age.png', dpi=300)\n\nprint(f'Average ages:\\n{avg_age}')",
  "execution_result": {
    "success": true,
    "output": "Average ages:\ncity\nNew York    35.2\nLA          32.8\nChicago     38.5",
    "execution_time": 1.23
  },
  "visualizations": [
    {
      "type": "static",
      "path": "/app/outputs/session123_output_avg_age.png",
      "filename": "session123_output_avg_age.png",
      "format": "png"
    }
  ],
  "error": null,
  "retry_count": 0
}
```

### 6. Get visualization

```bash
curl -X GET "http://localhost:8000/api/visualizations/session123_output_avg_age.png" \
  -H "Authorization: Bearer <your_token>" \
  --output chart.png
```

---

## Complete API Reference

### Authentication Endpoints

#### POST /api/auth/register
Register a new user.

**Body:**
```json
{
  "email": "user@example.com",
  "username": "username",
  "password": "password"
}
```

#### POST /api/auth/login
Login and get access token.

**Body:**
```json
{
  "email": "user@example.com",
  "password": "password"
}
```

#### GET /api/auth/me
Get current user information.

**Headers:** `Authorization: Bearer <token>`

#### POST /api/auth/logout
Logout (client should discard token).

---

### File Endpoints

#### POST /api/files/upload
Upload a CSV file.

**Headers:** `Authorization: Bearer <token>`
**Body:** FormData with `file` field
**Allowed formats:** csv, xlsx, xls
**Max size:** 100MB (configurable)

#### GET /api/files/
Get all files for current user.

**Headers:** `Authorization: Bearer <token>`

#### GET /api/files/{file_id}
Get specific file details.

**Headers:** `Authorization: Bearer <token>`

#### DELETE /api/files/{file_id}
Delete a file.

**Headers:** `Authorization: Bearer <token>`

---

### Chat Endpoints

#### POST /api/chats/
Create a new chat session.

**Headers:** `Authorization: Bearer <token>`
**Body:**
```json
{
  "csv_file_id": 1,
  "title": "Optional title"
}
```

#### GET /api/chats/
Get all chats for current user.

**Headers:** `Authorization: Bearer <token>`

#### GET /api/chats/{chat_id}
Get specific chat.

**Headers:** `Authorization: Bearer <token>`

#### GET /api/chats/{chat_id}/messages
Get all messages in a chat.

**Headers:** `Authorization: Bearer <token>`

#### POST /api/chats/analyze
Send analysis request.

**Headers:** `Authorization: Bearer <token>`
**Body:**
```json
{
  "chat_id": 1,
  "message": "Your analysis request",
  "csv_file_ids": [1, 2]  // Optional, for multi-file analysis
}
```

#### DELETE /api/chats/{chat_id}
Delete a chat.

**Headers:** `Authorization: Bearer <token>`

#### PATCH /api/chats/{chat_id}/title
Update chat title.

**Headers:** `Authorization: Bearer <token>`
**Body:**
```json
{
  "title": "New title"
}
```

---

### Visualization Endpoints

#### GET /api/visualizations/{filename}
Get a visualization file.

**Headers:** `Authorization: Bearer <token>`
**Returns:** Image file (PNG, SVG) or HTML file

---

## Example Workflows

### Complete Analysis Workflow

```python
import requests

BASE_URL = "http://localhost:8000"

# 1. Login
response = requests.post(f"{BASE_URL}/api/auth/login", json={
    "email": "user@example.com",
    "password": "password"
})
token = response.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# 2. Upload file
with open("data.csv", "rb") as f:
    files = {"file": f}
    response = requests.post(f"{BASE_URL}/api/files/upload",
                           files=files, headers=headers)
file_id = response.json()["id"]

# 3. Create chat
response = requests.post(f"{BASE_URL}/api/chats/",
                        json={"csv_file_id": file_id},
                        headers=headers)
chat_id = response.json()["id"]

# 4. Send analysis requests
questions = [
    "Show me basic statistics",
    "Create a histogram of the age column",
    "What's the correlation between age and salary?"
]

for question in questions:
    response = requests.post(f"{BASE_URL}/api/chats/analyze",
                           json={"chat_id": chat_id, "message": question},
                           headers=headers)
    result = response.json()
    print(f"Analysis: {result['analysis']}")
    print(f"Code executed: {result.get('code', 'N/A')[:100]}...")

    # Download visualizations
    for viz in result.get('visualizations', []):
        viz_response = requests.get(
            f"{BASE_URL}/api/visualizations/{viz['filename']}",
            headers=headers
        )
        with open(viz['filename'], 'wb') as f:
            f.write(viz_response.content)
```

### Multi-File Analysis

```python
# Upload multiple files
file_ids = []
for filename in ["sales.csv", "customers.csv"]:
    with open(filename, "rb") as f:
        files = {"file": f}
        response = requests.post(f"{BASE_URL}/api/files/upload",
                               files=files, headers=headers)
        file_ids.append(response.json()["id"])

# Create chat with first file
response = requests.post(f"{BASE_URL}/api/chats/",
                        json={"csv_file_id": file_ids[0]},
                        headers=headers)
chat_id = response.json()["id"]

# Analyze with multiple files
response = requests.post(f"{BASE_URL}/api/chats/analyze",
                        json={
                            "chat_id": chat_id,
                            "message": "Join sales and customers data, show top customers",
                            "csv_file_ids": file_ids
                        },
                        headers=headers)
```

---

## Error Responses

### 400 Bad Request
Invalid request data.

```json
{
  "detail": "Error description"
}
```

### 401 Unauthorized
Missing or invalid authentication token.

```json
{
  "detail": "Could not validate credentials"
}
```

### 404 Not Found
Resource not found.

```json
{
  "detail": "Resource not found"
}
```

### 500 Internal Server Error
Server error (code execution failed, etc.).

```json
{
  "detail": "Error description"
}
```

---

## Rate Limiting

Currently no rate limiting is implemented. Consider adding it in production:

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/api/chats/analyze")
@limiter.limit("10/minute")
async def analyze(...):
    ...
```

---

## Best Practices

1. **Always store tokens securely** - use environment variables or secure storage
2. **Handle token expiration** - implement token refresh logic
3. **Validate file sizes** before upload
4. **Use specific error handling** for better UX
5. **Implement retry logic** for network errors
6. **Clean up old visualizations** periodically

---

## Testing with Swagger UI

The easiest way to test the API:

1. Open http://localhost:8000/docs
2. Click "Authorize" button
3. Enter your credentials
4. Try any endpoint interactively

---

**Questions?** Check the main README or create an issue.
