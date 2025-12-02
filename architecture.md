# Архитектура проекта SMARTCARE

## Обзор системы

SMARTCARE - это комплексное программное обеспечение для управления дошкольными образовательными учреждениями, включающее веб-сайт и панели управления для разных ролей.

### Архитектурная схема

```mermaid
graph TB
    subgraph "Frontend Layer"
        A[React 18+ SPA]
        B[Router]
        C[Auth Module]
        D[Public Website]
        E[Admin Dashboard]
        F[Director Panel]
        G[Educator Panel]
        H[Parent Panel]
    end
    
    subgraph "API Layer"
        I[Django REST Framework]
        J[Authentication]
        K[Authorization]
        L[API Endpoints]
    end
    
    subgraph "Business Logic Layer"
        M[Django Apps]
        N[User Management]
        O[Kindergarten Management]
        P[Attendance System]
        Q[Schedule & Menu]
    end
    
    subgraph "Data Layer"
        R[SQLite Database]
        S[Models]
        T[Relationships]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    B --> H
    
    A --> I
    I --> J
    I --> K
    I --> L
    
    L --> M
    M --> N
    M --> O
    M --> P
    M --> Q
    
    M --> R
    R --> S
    S --> T
```

## Технологический стек

### Backend
- **Python 3.10+**
- **Django 5.x**
- **Django REST Framework 3.14+**
- **SQLite** (разработка), **PostgreSQL** (production)

### Frontend
- **React 18+**
- **React Router**
- **Redux/Zustand** (state management)
- **Ant Design/Material UI** (components)
- **Axios** (HTTP client)

### Языки интерфейса
- Русский (ru)
- Узбекский (латиница) (uz)

## Структура проекта

```
smartcare/
├── backend/                 # Django backend
│   ├── smartcare/         # Core configuration
│   ├── apps/
│   │   ├── users/         # User management
│   │   ├── kindergartens/ # Kindergarten management
│   │   ├── children/      # Child management
│   │   ├── attendance/    # Attendance tracking
│   │   ├── schedule/      # Daily schedule
│   │   ├── menu/          # Menu management
│   │   └── api/           # API endpoints
│   ├── static/
│   ├── templates/
│   └── manage.py
├── frontend/               # React frontend
│   ├── public/
│   ├── src/
│   │   ├── components/    # Reusable components
│   │   ├── pages/         # Page components
│   │   ├── services/      # API services
│   │   ├── store/         # State management
│   │   ├── i18n/          # Internationalization
│   │   └── utils/         # Utilities
│   ├── package.json
│   └── vite.config.js
├── docs/                   # Documentation
└── requirements.txt
```

## Модели данных

### User System (CustomUser)

```mermaid
erDiagram
    CUSTOM_USER {
        string phone_number PK
        string password
        string first_name
        string last_name
        string role
        datetime created_at
        datetime updated_at
    }
    
    CUSTOM_USER ||--o{ KINDERGARTEN : "directs"
    CUSTOM_USER ||--o{ CHILD : "parents"
    
    CUSTOM_USER {
        string phone_number PK
        string password
        string first_name
        string last_name
        string role
        datetime created_at
        datetime updated_at
    }
```

### Kindergarten Management

```mermaid
erDiagram
    KINDERGARTEN {
        int id PK
        string name
        string type
        string license_number
        date license_expiry_date
        string region
        string city
        string district
        string street
        string house
        string landmark
        string location_url
        string working_hours
        int meals_count
        string teaching_languages
        text extra_circles
        text comment
        boolean is_active
        datetime created_at
        datetime updated_at
    }
    
    GROUP {
        int id PK
        string name
        int kindergarten_id FK
        int educator_id FK
        datetime created_at
    }
    
    KINDERGARTEN ||--o{ GROUP : "contains"
    CUSTOM_USER ||--o{ GROUP : "educates"
```

### Child Management & Attendance

```mermaid
erDiagram
    CHILD {
        int id PK
        string fio
        string gender
        date dob
        int group_id FK
        datetime created_at
        datetime updated_at
    }
    
    PARENT_PROFILE {
        int id PK
        int user_id FK
        string relation_type
    }
    
    CHILDREN_PARENTS {
        int child_id FK
        int parent_id FK
    }
    
    ATTENDANCE {
        int id PK
        int child_id FK
        date date
        string status
        string reason
        datetime created_at
    }
    
    CHILD ||--o{ CHILDREN_PARENTS : "has"
    PARENT_PROFILE ||--o{ CHILDREN_PARENTS : "has"
    GROUP ||--o{ CHILD : "contains"
    CHILD ||--o{ ATTENDANCE : "has"
```

### Schedule & Menu Management

```mermaid
erDiagram
    DAILY_SCHEDULE {
        int id PK
        int kindergarten_id FK
        int group_id FK
        string schedule_type
        int day_of_week
        date date
        boolean is_template
    }
    
    SCHEDULE_DETAILS {
        int id PK
        int schedule_id FK
        time start_time
        time end_time
        string activity_name
    }
    
    MENU {
        int id PK
        int kindergarten_id FK
        int group_id FK
        string menu_type
        int day_of_week
        date date
        boolean is_template
    }
    
    MENU_DETAILS {
        int id PK
        int menu_id FK
        string meal_type
        string dish_names
    }
    
    KINDERGARTEN ||--o{ DAILY_SCHEDULE : "has"
    GROUP ||--o{ DAILY_SCHEDULE : "has"
    DAILY_SCHEDULE ||--o{ SCHEDULE_DETAILS : "contains"
    
    KINDERGARTEN ||--o{ MENU : "has"
    GROUP ||--o{ MENU : "has"
    MENU ||--o{ MENU_DETAILS : "contains"
```

## API Endpoints

### Authentication

```
POST /api/auth/login/          # Login by phone/password
POST /api/auth/logout/         # Logout
POST /api/auth/forgot-password/ # Forgot password (SMS/email)
POST /api/auth/reset-password/ # Reset password
```

### Kindergarten Management

```
GET    /api/kindergartens/           # List (Admin: all, Public: active only)
POST   /api/kindergartens/           # Create (Admin only)
GET    /api/kindergartens/{id}/      # Detail
PUT    /api/kindergartens/{id}/      # Update (Admin only)
DELETE /api/kindergartens/{id}/      # Delete (Admin only)
```

### Online Applications

```
GET    /api/online-applications/     # List (Admin only)
POST   /api/online-applications/     # Create (Public)
GET    /api/online-applications/{id}/ # Detail (Admin only)
DELETE /api/online-applications/{id}/ # Delete (Admin only)
```

### Children Management

```
GET    /api/children/                # List (Admin: all, Director/Educator: by permissions)
POST   /api/children/                # Create (Admin only)
GET    /api/children/{id}/           # Detail
PUT    /api/children/{id}/           # Update (Admin only)
DELETE /api/children/{id}/           # Delete (Admin only)
```

### Attendance

```
GET    /api/attendance/              # List (Educator: own groups, Parent: child, Director: all)
POST   /api/attendance/              # Create (Educator only)
GET    /api/attendance/{id}/         # Detail
PUT    /api/attendance/{id}/         # Update (Educator only)
DELETE /api/attendance/{id}/         # Delete (Educator only)
```

### Schedule & Menu

```
GET    /api/schedule/                # List
POST   /api/schedule/                # Create (Admin/Educator)
GET    /api/schedule/{id}/           # Detail
PUT    /api/schedule/{id}/           # Update (Admin/Educator)
DELETE /api/schedule/{id}/           # Delete (Admin/Educator)

GET    /api/menu/                    # List
POST   /api/menu/                    # Create (Admin/Educator)
GET    /api/menu/{id}/               # Detail
PUT    /api/menu/{id}/               # Update (Admin/Educator)
DELETE /api/menu/{id}/               # Delete (Admin/Educator)
```

## Frontend Architecture

### Component Structure

```mermaid
graph TB
    subgraph "Layout Components"
        A[App] --> B[Router]
        B --> C[AuthLayout]
        B --> D[PublicLayout]
        B --> E[AdminLayout]
        B --> F[DirectorLayout]
        B --> G[EducatorLayout]
        B --> H[ParentLayout]
    end
    
    subgraph "Page Components"
        C --> C1[LoginPage]
        D --> D1[LandingPage]
        D --> D2[KindergartenList]
        D --> D3[OnlineEnrollmentForm]
        
        E --> E1[AdminDashboard]
        E --> E2[KindergartenManagement]
        E --> E3[OnlineApplicationsList]
        
        F --> F1[DirectorDashboard]
        F --> F2[GroupManagement]
        
        G --> G1[EducatorDashboard]
        G --> G2[AttendanceManagement]
        
        H --> H1[ParentDashboard]
        H --> H2[ChildInfo]
    end
    
    subgraph "Shared Components"
        I[Header]
        J[Footer]
        K[SideNavigation]
        L[DataTable]
        M[ModalForm]
        N[LocalizationSwitcher]
    end
    
    C1 --> I
    D1 --> I
    E1 --> I
    F1 --> I
    G1 --> I
    H1 --> I
    
    E1 --> K
    F1 --> K
    G1 --> K
    H1 --> K
```

### State Management

```mermaid
graph LR
    subgraph "Store"
        A[Auth Slice] --> A1[user]
        A --> A2[isAuthenticated]
        A --> A3[permissions]
        
        B[UI Slice] --> B1[language]
        B --> B2[theme]
        B --> B3[loading]
        
        C[Data Slice] --> C1[kindergartens]
        C --> C2[children]
        C --> C3[attendance]
        C --> C4[schedule]
        C --> C5[menu]
    end
    
    subgraph "Components"
        D[LoginPage] --> A
        E[LandingPage] --> C
        F[AdminPanel] --> A
        F --> B
        F --> C
    end
```

## Security Considerations

### Authentication & Authorization
- JWT tokens for stateless authentication
- Role-based access control (RBAC)
- Phone number validation
- Password hashing with bcrypt

### Data Protection
- Input validation and sanitization
- CSRF protection
- SQL injection prevention
- XSS protection

### Privacy
- GDPR compliance
- Data encryption at rest
- Secure password reset flow

## Development Workflow

### Environment Setup
1. Clone repository
2. Setup virtual environment
3. Install dependencies
4. Configure environment variables
5. Run migrations
6. Start development servers

### Code Standards
- PEP8 for Python
- ESLint for JavaScript/React
- Git commit message conventions
- Code review process

### Testing Strategy
- Unit tests for models and API endpoints
- Integration tests for workflows
- E2E tests for critical user journeys
- Performance testing

## Deployment

### Development Environment
- Local SQLite database
- Django development server
- Vite development server

### Production Environment
- PostgreSQL database
- Gunicorn/uWSGI server
- Nginx reverse proxy
- React build optimization

### CI/CD Pipeline
- Automated testing
- Code quality checks
- Deployment automation
- Monitoring and logging