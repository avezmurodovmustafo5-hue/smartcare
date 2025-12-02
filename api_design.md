# API Design for SMARTCARE

## Authentication System

### JWT Authentication Strategy

```mermaid
sequenceDiagram
    participant Client
    participant AuthAPI
    participant UserDB
    participant ProtectedAPI
    
    Client->>AuthAPI: POST /api/auth/login
    Note over Client,AuthAPI: phone_number, password
    
    AuthAPI->>UserDB: Validate credentials
    UserDB-->>AuthAPI: User data
    
    AuthAPI->>AuthAPI: Generate JWT tokens
    AuthAPI-->>Client: { access_token, refresh_token }
    
    Client->>ProtectedAPI: GET /api/kindergartens/
    Note over Client,ProtectedAPI: Authorization: Bearer <token>
    
    ProtectedAPI->>ProtectedAPI: Validate token
    ProtectedAPI-->>Client: Protected data
```

### Authentication Endpoints

#### 1. Login
```
POST /api/auth/login/
Content-Type: application/json

Request Body:
{
    "phone_number": "+998901234567",
    "password": "secure_password123"
}

Response (200 OK):
{
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "user": {
        "id": 1,
        "phone_number": "+998901234567",
        "first_name": "Иван",
        "last_name": "Иванов",
        "role": "ADMIN",
        "is_active": true
    }
}

Error Responses:
400 Bad Request: {"error": "Invalid phone number or password"}
422 Unprocessable Entity: {"error": "User is inactive"}
```

#### 2. Logout
```
POST /api/auth/logout/
Authorization: Bearer <access_token>

Request Body:
{
    "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}

Response (200 OK):
{
    "message": "Successfully logged out"
}
```

#### 3. Refresh Token
```
POST /api/auth/refresh/
Content-Type: application/json

Request Body:
{
    "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}

Response (200 OK):
{
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

#### 4. Forgot Password
```
POST /api/auth/forgot-password/
Content-Type: application/json

Request Body:
{
    "phone_number": "+998901234567"
}

Response (200 OK):
{
    "message": "Password reset link sent to your phone number"
}

Error Responses:
404 Not Found: {"error": "User with this phone number not found"}
```

#### 5. Reset Password
```
POST /api/auth/reset-password/
Content-Type: application/json

Request Body:
{
    "phone_number": "+998901234567",
    "new_password": "new_secure_password123",
    "confirm_password": "new_secure_password123"
}

Response (200 OK):
{
    "message": "Password successfully reset"
}

Error Responses:
400 Bad Request: {"error": "Passwords do not match"}
404 Not Found: {"error": "User not found"}
```

## Kindergarten Management API

### Permission Matrix

| Endpoint | Admin | Director | Educator | Parent | Public |
|----------|-------|----------|----------|--------|--------|
| GET /api/kindergartens/ | All | Own only | Own only | Own only | Active only |
| POST /api/kindergartens/ | ✅ | ❌ | ❌ | ❌ | ❌ |
| GET /api/kindergartens/{id}/ | ✅ | Own only | Own only | Own only | Active only |
| PUT /api/kindergartens/{id}/ | ✅ | Own only | ❌ | ❌ | ❌ |
| DELETE /api/kindergartens/{id}/ | ✅ | ❌ | ❌ | ❌ | ❌ |

### Kindergarten Endpoints

#### 1. List Kindergartens
```
GET /api/kindergartens/?page=1&page_size=20&region=Tashkent&city=Tashkent&type=PRIVATE

Headers:
Authorization: Bearer <access_token> (optional for public access)

Query Parameters:
- page: Page number (default: 1)
- page_size: Items per page (default: 20, max: 100)
- region: Filter by region
- city: Filter by city
- type: Filter by type (PRIVATE, PPP, FAMILY)
- search: Search by name

Response (200 OK):
{
    "count": 150,
    "next": "http://api.example.com/api/kindergartens/?page=2",
    "previous": null,
    "results": [
        {
            "id": 1,
            "name": "Детский сад №1",
            "type": "PRIVATE",
            "license_number": "LIC-2024-001",
            "license_expiry_date": "2025-12-31",
            "address": {
                "region": "Tashkent",
                "city": "Tashkent",
                "district": "Yunusabad",
                "street": "Navoi",
                "house": "12A",
                "landmark": "Near School #123"
            },
            "location": "https://maps.google.com/?q=41.3,69.2",
            "working_hours": "8:00-18:00",
            "meals_count": 3,
            "teaching_languages": "Uzbek, Russian",
            "extra_circles": "Music, Art, Sports",
            "comment": "Good kindergarten",
            "is_active": true,
            "director": {
                "id": 1,
                "first_name": "Анна",
                "last_name": "Петрова"
            },
            "groups_count": 8,
            "children_count": 120,
            "created_at": "2024-01-15T10:30:00Z",
            "updated_at": "2024-01-20T15:45:00Z"
        }
    ]
}
```

#### 2. Create Kindergarten
```
POST /api/kindergartens/
Authorization: Bearer <access_token>
Content-Type: application/json

Request Body:
{
    "name": "Новый детский сад",
    "type": "PRIVATE",
    "license_number": "LIC-2024-002",
    "license_expiry_date": "2026-12-31",
    "address": {
        "region": "Tashkent",
        "city": "Tashkent",
        "district": "Mirzo-Ulugbek",
        "street": "Amir Temur",
        "house": "45",
        "landmark": "Near Park"
    },
    "location": "https://maps.google.com/?q=41.2,69.1",
    "working_hours": "7:00-19:00",
    "meals_count": 4,
    "teaching_languages": "Uzbek, English, Russian",
    "extra_circles": "Music, Art, Sports, Dance",
    "comment": "New modern kindergarten",
    "is_active": true,
    "director_id": 2
}

Response (201 Created):
{
    "id": 2,
    "name": "Новый детский сад",
    "type": "PRIVATE",
    "license_number": "LIC-2024-002",
    "license_expiry_date": "2026-12-31",
    // ... other fields
}

Error Responses:
400 Bad Request: {"error": "License number already exists"}
403 Forbidden: {"error": "You don't have permission to create kindergartens"}
422 Unprocessable Entity: {"address": {"city": ["This field is required."]}}
```

#### 3. Get Kindergarten Details
```
GET /api/kindergartens/1/
Authorization: Bearer <access_token>

Response (200 OK):
{
    "id": 1,
    "name": "Детский сад №1",
    "type": "PRIVATE",
    "license_number": "LIC-2024-001",
    "license_expiry_date": "2025-12-31",
    "address": {
        "region": "Tashkent",
        "city": "Tashkent",
        "district": "Yunusabad",
        "street": "Navoi",
        "house": "12A",
        "landmark": "Near School #123"
    },
    "location": "https://maps.google.com/?q=41.3,69.2",
    "working_hours": "8:00-18:00",
    "meals_count": 3,
    "teaching_languages": "Uzbek, Russian",
    "extra_circles": "Music, Art, Sports",
    "comment": "Good kindergarten",
    "is_active": true,
    "director": {
        "id": 1,
        "first_name": "Анна",
        "last_name": "Петрова"
    },
    "groups": [
        {
            "id": 1,
            "name": "Подготовительная группа",
            "educator": {
                "id": 3,
                "first_name": "Мария",
                "last_name": "Сидорова"
            },
            "children_count": 25
        }
    ],
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": "2024-01-20T15:45:00Z"
}

Error Responses:
403 Forbidden: {"error": "You don't have permission to view this kindergarten"}
404 Not Found: {"error": "Kindergarten not found"}
```

#### 4. Update Kindergarten
```
PUT /api/kindergartens/1/
Authorization: Bearer <access_token>
Content-Type: application/json

Request Body:
{
    "name": "Обновленный детский сад",
    "license_expiry_date": "2027-12-31",
    "working_hours": "7:30-18:30",
    "meals_count": 4,
    "is_active": false
}

Response (200 OK):
{
    // Updated kindergarten data
}

Error Responses:
403 Forbidden: {"error": "You don't have permission to update this kindergarten"}
404 Not Found: {"error": "Kindergarten not found"}
```

#### 5. Delete Kindergarten
```
DELETE /api/kindergartens/1/
Authorization: Bearer <access_token>

Response (204 No Content):

Error Responses:
403 Forbidden: {"error": "You don't have permission to delete this kindergarten"}
404 Not Found: {"error": "Kindergarten not found"}
422 Unprocessable Entity: {"error": "Cannot delete kindergarten with children"}
```

## Online Applications API

### Permission Matrix

| Endpoint | Admin | Director | Educator | Parent | Public |
|----------|-------|----------|----------|--------|--------|
| GET /api/online-applications/ | ✅ | Own KG only | ❌ | ❌ | ❌ |
| POST /api/online-applications/ | ❌ | ❌ | ❌ | ❌ | ✅ |
| GET /api/online-applications/{id}/ | ✅ | Own KG only | ❌ | ❌ | ❌ |
| DELETE /api/online-applications/{id}/ | ✅ | Own KG only | ❌ | ❌ | ❌ |

#### 1. List Applications
```
GET /api/online-applications/?kindergarten=1&is_read=false&page=1

Authorization: Bearer <access_token>

Query Parameters:
- kindergarten: Filter by kindergarten ID
- is_read: Filter by read status
- page: Page number

Response (200 OK):
{
    "count": 5,
    "next": null,
    "previous": null,
    "results": [
        {
            "id": 1,
            "kindergarten": {
                "id": 1,
                "name": "Детский сад №1"
            },
            "applicant_fio": "Иванов Иван Иванович",
            "applicant_relation_type": "FATHER",
            "child_fio": "Иванов Петр Иванович",
            "child_gender": "M",
            "child_dob": "2021-05-15",
            "contact_phone": "+998901234567",
            "application_date": "2024-01-20T14:30:00Z",
            "is_read": false
        }
    ]
}
```

#### 2. Create Application
```
POST /api/online-applications/
Content-Type: application/json

Request Body:
{
    "kindergarten": 1,
    "applicant_fio": "Иванов Иван Иванович",
    "applicant_relation_type": "FATHER",
    "child_fio": "Иванов Петр Иванович",
    "child_gender": "M",
    "child_dob": "2021-05-15",
    "contact_phone": "+998901234567",
    "captcha": "abc123xyz"
}

Response (201 Created):
{
    "id": 1,
    "kindergarten": {
        "id": 1,
        "name": "Детский сад №1"
    },
    "applicant_fio": "Иванов Иван Иванович",
    "applicant_relation_type": "FATHER",
    "child_fio": "Иванов Петр Иванович",
    "child_gender": "M",
    "child_dob": "2021-05-15",
    "contact_phone": "+998901234567",
    "application_date": "2024-01-20T14:30:00Z",
    "is_read": false
}

Error Responses:
400 Bad Request: {"error": "Invalid captcha"}
422 Unprocessable Entity: {"child_dob": ["Child must be between 2 and 7 years old"]}
```

## Children Management API

### Permission Matrix

| Endpoint | Admin | Director | Educator | Parent | Public |
|----------|-------|----------|----------|--------|--------|
| GET /api/children/ | All | Own KG only | Own groups only | Own children only | ❌ |
| POST /api/children/ | ✅ | ❌ | ❌ | ❌ | ❌ |
| GET /api/children/{id}/ | ✅ | Own KG only | Own groups only | Own children only | ❌ |
| PUT /api/children/{id}/ | ✅ | ❌ | ❌ | ❌ | ❌ |
| DELETE /api/children/{id}/ | ✅ | ❌ | ❌ | ❌ | ❌ |

#### 1. List Children
```
GET /api/children/?group=1&kindergarten=1&search=Иванов

Authorization: Bearer <access_token>

Query Parameters:
- group: Filter by group ID
- kindergarten: Filter by kindergarten ID
- search: Search by child name

Response (200 OK):
[
    {
        "id": 1,
        "fio": "Иванов Петр Иванович",
        "gender": "M",
        "dob": "2021-05-15",
        "group": {
            "id": 1,
            "name": "Подготовительная группа",
            "kindergarten": {
                "id": 1,
                "name": "Детский сад №1"
            }
        },
        "parents": [
            {
                "id": 2,
                "first_name": "Иван",
                "last_name": "Иванов",
                "relation_type": "FATHER"
            }
        ],
        "attendance_stats": {
            "present_days": 150,
            "absent_days": 10,
            "came_before_lunch": 5,
            "left_after_lunch": 3
        }
    }
]
```

#### 2. Create Child
```
POST /api/children/
Authorization: Bearer <access_token>
Content-Type: application/json

Request Body:
{
    "fio": "Петров Алексей Сидорович",
    "gender": "M",
    "dob": "2020-08-12",
    "group": 1,
    "parents": [
        {
            "parent_id": 3,
            "relation_type": "MOTHER"
        }
    ]
}

Response (201 Created):
{
    "id": 2,
    "fio": "Петров Алексей Сидорович",
    "gender": "M",
    "dob": "2020-08-12",
    "group": {
        "id": 1,
        "name": "Подготовительная группа"
    },
    "parents": [
        {
            "id": 3,
            "first_name": "Анна",
            "last_name": "Петрова",
            "relation_type": "MOTHER"
        }
    ]
}

Validation Rules:
- Child must be between 2 and 7 years old
- Group must exist and be active
- Parents must be registered users
- Child must be linked to at least one parent
```

## Attendance API

### Permission Matrix

| Endpoint | Admin | Director | Educator | Parent | Public |
|----------|-------|----------|----------|--------|--------|
| GET /api/attendance/ | All | Own KG only | Own groups only | Own children only | ❌ |
| POST /api/attendance/ | ❌ | ❌ | Own groups only | ❌ | ❌ |
| GET /api/attendance/{id}/ | ✅ | Own KG only | Own groups only | Own children only | ❌ |
| PUT /api/attendance/{id}/ | ❌ | ❌ | Own groups only | ❌ | ❌ |
| DELETE /api/attendance/{id}/ | ❌ | ❌ | Own groups only | ❌ | ❌ |

#### 1. Mark Attendance
```
POST /api/attendance/
Authorization: Bearer <access_token>
Content-Type: application/json

Request Body:
{
    "records": [
        {
            "child_id": 1,
            "date": "2024-01-22",
            "status": "PRESENT"
        },
        {
            "child_id": 2,
            "date": "2024-01-22",
            "status": "ABSENT",
            "reason": "Болезнь"
        }
    ]
}

Response (201 Created):
{
    "created": 2,
    "updated": 0,
    "records": [
        {
            "id": 100,
            "child": {
                "id": 1,
                "fio": "Иванов Петр"
            },
            "date": "2024-01-22",
            "status": "PRESENT",
            "reason": ""
        }
    ]
}

Error Responses:
403 Forbidden: {"error": "You can only mark attendance for your groups"}
422 Unprocessable Entity: {"records": [{"child_id": ["Child not found in your groups"]}]
```

#### 2. Get Attendance Report
```
GET /api/attendance/?child=1&date_from=2024-01-01&date_to=2024-01-31&group=1

Authorization: Bearer <access_token>

Query Parameters:
- child: Filter by child ID
- group: Filter by group ID
- date_from: Start date
- date_to: End date

Response (200 OK):
{
    "child": {
        "id": 1,
        "fio": "Иванов Петр"
    },
    "period": {
        "from": "2024-01-01",
        "to": "2024-01-31"
    },
    "summary": {
        "total_days": 22,
        "present_days": 20,
        "absent_days": 2,
        "came_before_lunch": 1,
        "left_after_lunch": 0
    },
    "daily_records": [
        {
            "date": "2024-01-02",
            "status": "PRESENT",
            "reason": ""
        },
        {
            "date": "2024-01-03",
            "status": "ABSENT",
            "reason": "Болезнь"
        }
    ]
}
```

## Schedule & Menu API

### Permission Matrix

| Endpoint | Admin | Director | Educator | Parent | Public |
|----------|-------|----------|----------|--------|--------|
| GET /api/schedule/ | All | Own KG only | Own groups only | Own children only | ❌ |
| POST /api/schedule/ | ✅ | ✅ | ✅ | ❌ | ❌ |
| GET /api/schedule/{id}/ | ✅ | Own KG only | Own groups only | Own children only | ❌ |
| PUT /api/schedule/{id}/ | ✅ | ✅ | ✅ | ❌ | ❌ |
| DELETE /api/schedule/{id}/ | ✅ | ✅ | ✅ | ❌ | ❌ |

#### 1. Create Schedule
```
POST /api/schedule/
Authorization: Bearer <access_token>
Content-Type: application/json

Request Body:
{
    "kindergarten": 1,
    "group": 1,
    "schedule_type": "WEEKDAY",
    "day_of_week": 1,  // Monday
    "is_template": true,
    "details": [
        {
            "start_time": "08:00:00",
            "end_time": "08:30:00",
            "activity_name": "Утренняя гимнастика"
        },
        {
            "start_time": "08:30:00",
            "end_time": "09:00:00",
            "activity_name": "Завтрак"
        }
    ]
}

Response (201 Created):
{
    "id": 1,
    "kindergarten": 1,
    "group": 1,
    "schedule_type": "WEEKDAY",
    "day_of_week": 1,
    "is_template": true,
    "details": [
        {
            "id": 1,
            "start_time": "08:00:00",
            "end_time": "08:30:00",
            "activity_name": "Утренняя гимнастика"
        }
    ]
}
```

#### 2. Get Schedule for Date
```
GET /api/schedule/?group=1&date=2024-01-22

Authorization: Bearer <access_token>

Response (200 OK):
{
    "date": "2024-01-22",
    "day_of_week": 1,
    "schedule": {
        "id": 1,
        "details": [
            {
                "start_time": "08:00:00",
                "end_time": "08:30:00",
                "activity_name": "Утренняя гимнастика"
            }
        ]
    }
}
```

## Error Handling

### Standard Error Response Format
```json
{
    "error": "Error message",
    "code": "ERROR_CODE",
    "details": {
        "field1": ["Error message 1"],
        "field2": ["Error message 2"]
    }
}
```

### HTTP Status Codes
- 200 OK: Success
- 201 Created: Resource created
- 204 No Content: Success with no content
- 400 Bad Request: Client error
- 401 Unauthorized: Authentication required
- 403 Forbidden: Insufficient permissions
- 404 Not Found: Resource not found
- 422 Unprocessable Entity: Validation error
- 500 Internal Server Error: Server error

## Rate Limiting

### Limits by Role
- Admin: 1000 requests/hour
- Director: 500 requests/hour
- Educator: 300 requests/hour
- Parent: 200 requests/hour
- Public: 100 requests/hour

### Headers
```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1642677600
```

## Security Headers

### Required Headers
```
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
X-XSS-Protection: 1; mode=block
Strict-Transport-Security: max-age=31536000; includeSubDomains
Content-Security-Policy: default-src 'self'
```

## API Versioning

### Version Strategy
- URL-based versioning: `/api/v1/kindergartens/`
- Header-based versioning: `Accept: application/vnd.api+json;version=1.0`
- Default version: v1

### Deprecation Policy
- 6 months notice before deprecation
- 12 months support after deprecation
- Clear migration path documentation