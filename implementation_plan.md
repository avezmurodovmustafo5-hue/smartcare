# Implementation Plan for SMARTCARE

## Project Overview

SMARTCARE - это комплексное программное обеспечение для управления дошкольными образовательными учреждениями, включающее веб-сайт и панели управления для разных ролей.

### Цели проекта
- Создание безопасной и масштабируемой системы управления детскими садами
- Реализация многоролевой системы доступа (Admin, Director, Educator, Parent)
- Обеспечение двуязычной поддержки (Русский, Узбекский)
- Интеграция системы посещаемости, расписания и меню
- Обеспечение высокой производительности и надежности

## Phase 1: Foundation Setup (Week 1-2)

### 1.1 Project Structure Setup

#### Backend Structure
```
backend/
├── smartcare/                 # Core configuration
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings/
│   │   ├── __init__.py
│   │   ├── base.py           # Base settings
│   │   ├── development.py    # Development settings
│   │   ├── production.py     # Production settings
│   │   └── testing.py        # Testing settings
│   ├── urls.py
│   └── wsgi.py
├── apps/                     # Django applications
│   ├── users/               # User management
│   ├── kindergartens/       # Kindergarten management
│   ├── children/            # Child management
│   ├── attendance/          # Attendance tracking
│   ├── schedule/            # Daily schedule
│   ├── menu/                # Menu management
│   ├── api/                 # API endpoints
│   └── common/              # Common utilities
├── static/                  # Static files
├── templates/               # Template files
├── manage.py
└── requirements/
    ├── base.txt             # Base requirements
    ├── development.txt      # Development requirements
    └── production.txt       # Production requirements
```

#### Frontend Structure
```
frontend/
├── public/                   # Public assets
├── src/
│   ├── components/          # Reusable components
│   ├── pages/               # Page components
│   ├── layouts/             # Layout components
│   ├── services/            # API services
│   ├── store/               # State management
│   ├── hooks/               # Custom hooks
│   ├── utils/               # Utilities
│   ├── i18n/                # Internationalization
│   ├── types/               # TypeScript types
│   ├── styles/              # Styles and themes
│   ├── router/              # Routing configuration
│   ├── App.tsx              # Main app component
│   └── main.tsx             # Entry point
├── package.json
├── vite.config.ts
└── tsconfig.json
```

### 1.2 Development Environment Setup

#### Tools and Dependencies
```bash
# Backend dependencies
pip install django==5.0
pip install djangorestframework==3.14
pip install django-cors-headers==4.3
pip install django-redis==5.4
pip install psycopg2-binary==2.9
pip install python-decouple==3.8
pip install pillow==10.0
pip install cryptography==41.0

# Frontend dependencies
npm install react@18 react-dom@18
npm install @tanstack/react-query@4
npm install @reduxjs/toolkit@1.9 react-redux@8
npm install react-router-dom@6
npm install antd@5 @ant-design/icons@5
npm install axios@1.4
npm install react-hook-form@7 @hookform/resolvers@3
npm install yup@1
npm install i18next@23 react-i18next@12
npm install styled-components@5
npm install @types/styled-components@5

# Development tools
npm install --save-dev typescript@5
npm install --save-dev vite@4
npm install --save-dev eslint@8 prettier@2
npm install --save-dev @testing-library/react@13 jest@29
```

#### Environment Configuration
```bash
# Create .env file for development
cat > .env << EOF
# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DATABASE_URL=sqlite:///db.sqlite3

# Redis
REDIS_URL=redis://localhost:6379/0

# Frontend
VITE_API_BASE_URL=http://localhost:8000/api

# Email
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend

# Security
SECURE_SSL_REDIRECT=False
SESSION_COOKIE_SECURE=False
CSRF_COOKIE_SECURE=False
EOF
```

## Phase 2: Core Models and Authentication (Week 2-3)

### 2.1 Custom User Model Implementation

#### User Model Structure
```python
# apps/users/models.py
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.db import models
from django.core.validators import RegexValidator
from phonenumber_field.modelfields import PhoneNumberField

class CustomUserManager(BaseUserManager):
    def create_user(self, phone_number, password=None, **extra_fields):
        if not phone_number:
            raise ValueError(_('Phone number is required'))
        
        phone_number = self.normalize_phone(phone_number)
        validate_phone_number(phone_number)
        
        user = self.model(phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, phone_number, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'ADMIN')
        
        return self.create_user(phone_number, password, **extra_fields)

class CustomUser(AbstractBaseUser):
    ROLE_CHOICES = [
        ('ADMIN', 'Admin'),
        ('DIRECTOR', 'Director'),
        ('EDUCATOR', 'Educator'),
        ('PARENT', 'Parent'),
    ]
    
    phone_number = PhoneNumberField(unique=True, region='UZ')
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(auto_now=True)
    
    objects = CustomUserManager()
    
    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = ['first_name', 'last_name', 'role']
    
    class Meta:
        verbose_name = _('User')
        verbose_name_plural = _('Users')
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def get_short_name(self):
        return self.first_name
```

#### Authentication Serializers
```python
# apps/users/serializers.py
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import CustomUser

class CustomUserSerializer(serializers.ModelSerializer):
    phone_number = serializers.CharField(validators=[PhoneValidator()])
    password = serializers.CharField(write_only=True, min_length=8)
    
    class Meta:
        model = CustomUser
        fields = ['id', 'phone_number', 'password', 'first_name', 'last_name', 'role']
        extra_kwargs = {'password': {'write_only': True}}
    
    def create(self, validated_data):
        user = CustomUser.objects.create_user(**validated_data)
        return user

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    phone_number = serializers.CharField(required=True)
    password = serializers.CharField(write_only=True, required=True)
    
    def validate(self, attrs):
        # Custom validation logic
        data = super().validate(attrs)
        data.update({
            'user': {
                'id': self.user.id,
                'phone_number': self.user.phone_number,
                'first_name': self.user.first_name,
                'last_name': self.user.last_name,
                'role': self.user.role,
            }
        })
        return data
```

### 2.2 Core Models Implementation

#### Kindergarten Model
```python
# apps/kindergartens/models.py
from django.db import models
from apps.users.models import CustomUser

class Kindergarten(models.Model):
    KINDERGARTEN_TYPES = [
        ('PRIVATE', 'Частный'),
        ('PPP', 'ГЧП'),
        ('FAMILY', 'Семейный'),
    ]
    
    name = models.CharField(max_length=200, verbose_name="Название")
    type = models.CharField(max_length=20, choices=KINDERGARTEN_TYPES, verbose_name="Тип")
    license_number = models.CharField(max_length=50, unique=True, verbose_name="Номер лицензии")
    license_expiry_date = models.DateField(verbose_name="Срок действия лицензии")
    
    # Address fields
    region = models.CharField(max_length=100, verbose_name="Регион")
    city = models.CharField(max_length=100, verbose_name="Город")
    district = models.CharField(max_length=100, verbose_name="Район")
    street = models.CharField(max_length=200, verbose_name="Улица")
    house = models.CharField(max_length=20, verbose_name="Дом")
    
    landmark = models.CharField(max_length=200, blank=True, verbose_name="Ориентир")
    location = models.URLField(blank=True, verbose_name="Координаты/URL")
    working_hours = models.CharField(max_length=50, default="8:00-18:00", verbose_name="Часы работы")
    meals_count = models.IntegerField(choices=[(i, i) for i in range(1, 6)], default=3, verbose_name="Количество приемов пищи")
    teaching_languages = models.CharField(max_length=200, verbose_name="Языки обучения")
    extra_circles = models.TextField(blank=True, verbose_name="Дополнительные кружки")
    comment = models.TextField(blank=True, verbose_name="Комментарий")
    is_active = models.BooleanField(default=True, verbose_name="Активен")
    
    director = models.OneToOneField(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='kindergarten_director')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Детский сад"
        verbose_name_plural = "Детские сады"
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name
```

#### Child and Group Models
```python
# apps/children/models.py
from django.db import models
from apps.kindergartens.models import Kindergarten

class Group(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название группы")
    kindergarten = models.ForeignKey(Kindergarten, on_delete=models.CASCADE, related_name='groups', verbose_name="Детский сад")
    educator = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='groups', verbose_name="Воспитатель")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['name', 'kindergarten']
        verbose_name = "Группа"
        verbose_name_plural = "Группы"
    
    def __str__(self):
        return f"{self.name} - {self.kindergarten.name}"

class Child(models.Model):
    GENDER_CHOICES = [
        ('M', 'Мальчик'),
        ('F', 'Девочка'),
    ]
    
    fio = models.CharField(max_length=200, verbose_name="ФИО")
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, verbose_name="Пол")
    dob = models.DateField(verbose_name="Дата рождения")
    group = models.ForeignKey(Group, on_delete=models.SET_NULL, null=True, blank=True, related_name='children', verbose_name="Группа")
    
    parents = models.ManyToManyField(CustomUser, through='ChildParent', related_name='children', verbose_name="Родители")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Ребенок"
        verbose_name_plural = "Дети"
    
    def __str__(self):
        return self.fio
```

## Phase 3: API Development (Week 3-4)

### 3.1 API Views and Serializers

#### Kindergarten API
```python
# apps/kindergartens/api/views.py
from rest_framework import viewsets, permissions, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Kindergarten
from .serializers import KindergartenSerializer
from apps.users.permissions import IsAdmin, IsDirector, IsEducator, IsParent

class KindergartenViewSet(viewsets.ModelViewSet):
    queryset = Kindergarten.objects.all()
    serializer_class = KindergartenSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['type', 'region', 'city']
    search_fields = ['name', 'address__city', 'address__region']
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.IsAuthenticated]
        else:
            permission_classes = [IsAdmin]
        return [permission() for permission in permission_classes]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        if user.role == 'ADMIN':
            return queryset
        elif user.role == 'DIRECTOR':
            return queryset.filter(director=user)
        elif user.role == 'EDUCATOR':
            return queryset.filter(groups__educator=user).distinct()
        elif user.role == 'PARENT':
            return queryset.filter(groups__children__parents=user).distinct()
        
        return queryset.none()
    
    @action(detail=True, methods=['get'])
    def statistics(self, request, pk=None):
        kindergarten = self.get_object()
        stats = {
            'total_groups': kindergarten.groups.count(),
            'total_children': kindergarten.groups.aggregate(
                total=models.Count('children')
            )['total'],
            'total_educators': kindergarten.groups.values('educator').distinct().count(),
        }
        return Response(stats)
```

#### Attendance API
```python
# apps/attendance/api/views.py
from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from .models import Attendance
from .serializers import AttendanceSerializer
from apps.users.permissions import IsAdmin, IsDirector, IsEducator, IsParent

class AttendanceViewSet(viewsets.ModelViewSet):
    queryset = Attendance.objects.all()
    serializer_class = AttendanceSerializer
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.IsAuthenticated]
        elif self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [IsEducator]
        else:
            permission_classes = [permissions.IsAuthenticated]
        return [permission() for permission in permission_classes]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        if user.role == 'ADMIN':
            return queryset
        elif user.role == 'DIRECTOR':
            return queryset.filter(child__group__kindergarten__director=user)
        elif user.role == 'EDUCATOR':
            return queryset.filter(child__group__educator=user)
        elif user.role == 'PARENT':
            return queryset.filter(child__parents=user)
        
        return queryset.none()
    
    @action(detail=False, methods=['post'])
    def bulk_mark(self, request):
        records_data = request.data.get('records', [])
        created_records = []
        
        for record_data in records_data:
            serializer = self.get_serializer(data=record_data)
            if serializer.is_valid():
                record = serializer.save()
                created_records.append(record)
        
        return Response({
            'created': len(created_records),
            'records': AttendanceSerializer(created_records, many=True).data
        }, status=201)
```

### 3.2 API URLs Configuration
```python
# apps/api/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.kindergartens.api.views import KindergartenViewSet
from apps.children.api.views import ChildViewSet
from apps.attendance.api.views import AttendanceViewSet
from apps.schedule.api.views import ScheduleViewSet
from apps.menu.api.views import MenuViewSet
from apps.users.api.views import UserViewSet

router = DefaultRouter()
router.register(r'kindergartens', KindergartenViewSet)
router.register(r'children', ChildViewSet)
router.register(r'attendance', AttendanceViewSet)
router.register(r'schedule', ScheduleViewSet)
router.register(r'menu', MenuViewSet)
router.register(r'users', UserViewSet, basename='user')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/', include('rest_framework.urls')),
]
```

## Phase 4: Frontend Core Implementation (Week 4-6)

### 4.1 React Application Setup

#### Main App Component
```typescript
// src/App.tsx
import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { Provider } from 'react-redux';
import { ConfigProvider } from 'antd';
import ruRU from 'antd/locale/ru_RU';
import uzUZ from 'antd/locale/uz_UZ';
import { store } from './store';
import { useAppSelector } from './hooks';
import { ProtectedRoute } from './components/common/ProtectedRoute';
import { PublicLayout } from './layouts/PublicLayout';
import { AdminLayout } from './layouts/AdminLayout';
import { DirectorLayout } from './layouts/DirectorLayout';
import { EducatorLayout } from './layouts/EducatorLayout';
import { ParentLayout } from './layouts/ParentLayout';

const App: React.FC = () => {
    const language = useAppSelector(state => state.ui.language);
    
    return (
        <Provider store={store}>
            <ConfigProvider locale={language === 'ru' ? ruRU : uzUZ}>
                <Router>
                    <Routes>
                        {/* Public routes */}
                        <Route path="/" element={<PublicLayout />}>
                            <Route index element={<LandingPage />} />
                            <Route path="kindergartens" element={<KindergartenList />} />
                            <Route path="enrollment" element={<OnlineEnrollmentForm />} />
                        </Route>
                        
                        {/* Auth routes */}
                        <Route path="/login" element={<LoginPage />} />
                        
                        {/* Protected routes */}
                        <Route path="/admin" element={
                            <ProtectedRoute roles={['ADMIN']}>
                                <AdminLayout />
                            </ProtectedRoute>
                        }>
                            <Route index element={<Navigate to="/admin/dashboard" replace />} />
                            <Route path="dashboard" element={<AdminDashboard />} />
                            <Route path="kindergartens" element={<KindergartenManagement />} />
                            <Route path="applications" element={<OnlineApplicationsList />} />
                            <Route path="children" element={<ChildrenManagement />} />
                        </Route>
                        
                        {/* Similar routes for other roles */}
                    </Routes>
                </Router>
            </ConfigProvider>
        </Provider>
    );
};

export default App;
```

#### State Management Setup
```typescript
// src/store/index.ts
import { configureStore } from '@reduxjs/toolkit';
import { setupListeners } from '@reduxjs/toolkit/query';
import { apiSlice } from './services/api';
import authReducer from './slices/authSlice';
import uiReducer from './slices/uiSlice';
import dataReducer from './slices/dataSlice';

export const store = configureStore({
    reducer: {
        [apiSlice.reducerPath]: apiSlice.reducer,
        auth: authReducer,
        ui: uiReducer,
        data: dataReducer,
    },
    middleware: (getDefaultMiddleware) =>
        getDefaultMiddleware().concat(apiSlice.middleware),
    devTools: process.env.NODE_ENV !== 'production',
});

setupListeners(store.dispatch);

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
```

### 4.2 Key Components Implementation

#### DataTable Component
```typescript
// src/components/common/DataTable.tsx
import React from 'react';
import { Table, Pagination, Button, Space, Checkbox } from 'antd';
import { PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons';

interface Column<T> {
    key: keyof T | string;
    title: string;
    render?: (value: any, record: T, index: number) => React.ReactNode;
    width?: number | string;
}

interface DataTableProps<T> {
    columns: Column<T>[];
    data: T[];
    loading?: boolean;
    pagination?: {
        current: number;
        total: number;
        pageSize: number;
        onChange: (page: number, pageSize?: number) => void;
    };
    actions?: {
        label: string;
        icon?: React.ReactNode;
        onClick: (record: T) => void;
        type?: 'primary' | 'default' | 'danger';
    }[];
    selectable?: boolean;
    onSelectionChange?: (selected: T[]) => void;
    onCreate?: () => void;
}

const DataTable = <T extends { id: number }>({
    columns,
    data,
    loading = false,
    pagination,
    actions,
    selectable = false,
    onSelectionChange,
    onCreate
}: DataTableProps<T>) => {
    const [selectedRowKeys, setSelectedRowKeys] = React.useState<number[]>([]);

    const onSelectChange = (newSelectedRowKeys: React.Key[]) => {
        setSelectedRowKeys(newSelectedRowKeys as number[]);
        if (onSelectionChange) {
            const selectedData = data.filter(item => newSelectedRowKeys.includes(item.id));
            onSelectionChange(selectedData);
        }
    };

    const rowSelection = selectable ? {
        selectedRowKeys,
        onChange: onSelectChange,
    } : undefined;

    const actionColumn = actions ? {
        title: 'Действия',
        key: 'action',
        render: (_: any, record: T) => (
            <Space size="middle">
                {actions.map((action, index) => (
                    <Button
                        key={index}
                        type={action.type || 'default'}
                        icon={action.icon}
                        onClick={() => action.onClick(record)}
                    >
                        {action.label}
                    </Button>
                ))}
            </Space>
        ),
    } : null;

    const tableColumns = [
        ...columns.map(col => ({
            ...col,
            dataIndex: col.key,
            key: col.key,
        })),
        ...(actionColumn ? [actionColumn] : []),
    ];

    return (
        <div className="data-table">
            {onCreate && (
                <div className="table-header">
                    <Button type="primary" icon={<PlusOutlined />} onClick={onCreate}>
                        Добавить
                    </Button>
                </div>
            )}
            
            <Table
                columns={tableColumns}
                dataSource={data}
                loading={loading}
                rowSelection={rowSelection}
                pagination={false}
                rowKey="id"
            />
            
            {pagination && (
                <div className="table-pagination">
                    <Pagination
                        current={pagination.current}
                        total={pagination.total}
                        pageSize={pagination.pageSize}
                        onChange={pagination.onChange}
                    />
                </div>
            )}
        </div>
    );
};

export default DataTable;
```

## Phase 5: Advanced Features (Week 6-7)

### 5.1 Internationalization (i18n)

#### i18n Setup
```typescript
// src/i18n/index.ts
import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import ru from './locales/ru.json';
import uz from './locales/uz.json';

const resources = {
    ru: {
        translation: ru
    },
    uz: {
        translation: uz
    }
};

i18n
    .use(initReactI18next)
    .init({
        resources,
        lng: localStorage.getItem('language') || 'ru',
        fallbackLng: 'ru',
        interpolation: {
            escapeValue: false
        },
        react: {
            useSuspense: false
        }
    });

export default i18n;
```

#### Translation Files
```json
// src/i18n/locales/ru.json
{
    "common": {
        "save": "Сохранить",
        "cancel": "Отмена",
        "delete": "Удалить",
        "edit": "Редактировать",
        "create": "Создать",
        "update": "Обновить",
        "search": "Поиск",
        "loading": "Загрузка...",
        "error": "Ошибка",
        "success": "Успешно",
        "confirm": "Подтвердить",
        "back": "Назад",
        "next": "Далее",
        "previous": "Назад",
        "close": "Закрыть",
        "select": "Выбрать",
        "clearSelection": "Очистить выбор",
        "selectedRows": "{{count}} выбрано",
        "noData": "Нет данных",
        "actions": "Действия"
    },
    "auth": {
        "login": "Вход",
        "logout": "Выход",
        "phone": "Телефон",
        "password": "Пароль",
        "loginButton": "Войти",
        "forgotPassword": "Забыли пароль?",
        "invalidCredentials": "Неверный телефон или пароль"
    },
    "dashboard": {
        "title": "Панель управления",
        "home": "Главная",
        "welcome": "Добро пожаловать, {{name}}!"
    },
    "kindergarten": {
        "title": "Детские сады",
        "name": "Название",
        "type": "Тип",
        "license": "Лицензия",
        "address": "Адрес",
        "director": "Директор",
        "groups": "Группы",
        "children": "Дети",
        "actions": {
            "view": "Просмотреть",
            "edit": "Редактировать",
            "delete": "Удалить",
            "add": "Добавить детский сад"
        }
    }
}
```

### 5.2 Real-time Features

#### WebSocket Integration
```typescript
// src/services/websocket.ts
import { io, Socket } from 'socket.io-client';
import { store } from '../store';
import { showNotification } from '../store/slices/uiSlice';

class WebSocketService {
    private socket: Socket | null = null;
    
    connect() {
        const token = localStorage.getItem('access_token');
        
        this.socket = io(import.meta.env.VITE_WS_URL || 'http://localhost:8000', {
            auth: {
                token
            }
        });
        
        this.socket.on('connect', () => {
            console.log('WebSocket connected');
        });
        
        this.socket.on('attendance_update', (data) => {
            store.dispatch(showNotification({
                type: 'info',
                message: 'Обновление посещаемости',
                description: `Ребенок ${data.child_name} - ${data.status}`
            }));
        });
        
        this.socket.on('application_received', (data) => {
            store.dispatch(showNotification({
                type: 'success',
                message: 'Новая заявка',
                description: `Поступила заявка от ${data.applicant_fio}`
            }));
        });
    }
    
    disconnect() {
        if (this.socket) {
            this.socket.disconnect();
            this.socket = null;
        }
    }
    
    emit(event: string, data: any) {
        if (this.socket) {
            this.socket.emit(event, data);
        }
    }
}

export const webSocketService = new WebSocketService();
```

## Phase 6: Testing and Quality Assurance (Week 7-8)

### 6.1 Testing Strategy

#### Backend Tests
```python
# apps/kindergartens/tests/test_models.py
from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Kindergarten, Group, Child

User = get_user_model()

class KindergartenModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            phone_number='+998901234567',
            password='testpass123',
            role='DIRECTOR'
        )
        
        self.kindergarten = Kindergarten.objects.create(
            name='Test Kindergarten',
            type='PRIVATE',
            license_number='LIC-001',
            license_expiry_date='2025-12-31',
            region='Tashkent',
            city='Tashkent',
            district='Yunusabad',
            street='Navoi',
            house='12A',
            director=self.user
        )
    
    def test_kindergarten_creation(self):
        self.assertEqual(self.kindergarten.name, 'Test Kindergarten')
        self.assertEqual(self.kindergarten.type, 'PRIVATE')
        self.assertEqual(self.kindergarten.director, self.user)
    
    def test_kindergarten_str(self):
        self.assertEqual(str(self.kindergarten), 'Test Kindergarten')
    
    def test_license_number_uniqueness(self):
        with self.assertRaises(Exception):
            Kindergarten.objects.create(
                name='Another Kindergarten',
                type='PRIVATE',
                license_number='LIC-001',  # Same license number
                license_expiry_date='2025-12-31',
                region='Tashkent',
                city='Tashkent',
                district='Yunusabad',
                street='Navoi',
                house='12A'
            )

# API Tests
from rest_framework.test import APITestCase
from rest_framework import status

class KindergartenAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            phone_number='+998901234567',
            password='testpass123',
            role='ADMIN'
        )
        self.client.force_authenticate(user=self.user)
    
    def test_create_kindergarten(self):
        data = {
            'name': 'New Kindergarten',
            'type': 'PRIVATE',
            'license_number': 'LIC-002',
            'license_expiry_date': '2025-12-31',
            'region': 'Tashkent',
            'city': 'Tashkent',
            'district': 'Yunusabad',
            'street': 'Navoi',
            'house': '15B'
        }
        
        response = self.client.post('/api/kindergartens/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['name'], 'New Kindergarten')
```

#### Frontend Tests
```typescript
// src/components/common/DataTable.test.tsx
import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import DataTable from './DataTable';

describe('DataTable Component', () => {
    const mockData = [
        { id: 1, name: 'Test 1', type: 'PRIVATE' },
        { id: 2, name: 'Test 2', type: 'PPP' },
    ];
    
    const mockColumns = [
        { key: 'name', title: 'Name' },
        { key: 'type', title: 'Type' },
    ];
    
    it('renders table with data', () => {
        render(
            <DataTable
                columns={mockColumns}
                data={mockData}
            />
        );
        
        expect(screen.getByText('Test 1')).toBeInTheDocument();
        expect(screen.getByText('Test 2')).toBeInTheDocument();
    });
    
    it('handles row selection', () => {
        const mockOnSelectionChange = jest.fn();
        
        render(
            <DataTable
                columns={mockColumns}
                data={mockData}
                selectable={true}
                onSelectionChange={mockOnSelectionChange}
            />
        );
        
        const checkboxes = screen.getAllByRole('checkbox');
        fireEvent.click(checkboxes[1]); // Select first row
        
        expect(mockOnSelectionChange).toHaveBeenCalledWith([mockData[0]]);
    });
});
```

### 6.2 Performance Testing

#### Load Testing with Artillery
```yaml
# tests/load-test.yml
config:
  target: 'http://localhost:8000'
  phases:
    - duration: 60
      arrivalRate: 10
    - duration: 120
      arrivalRate: 50
    - duration: 60
      arrivalRate: 100
  defaults:
    headers:
      Authorization: 'Bearer YOUR_ACCESS_TOKEN'

scenarios:
  - name: 'API Load Test'
    weight: 70
    flow:
      - get:
          url: '/api/kindergartens/'
      - get:
          url: '/api/kindergartens/1/'
      - post:
          url: '/api/attendance/bulk_mark/'
          json:
            records:
              - child_id: 1
                date: '2024-01-01'
                status: 'PRESENT'

  - name: 'Authentication Test'
    weight: 30
    flow:
      - post:
          url: '/api/auth/login/'
          json:
            phone_number: '+998901234567'
            password: 'testpass123'
```

## Phase 7: Deployment and Monitoring (Week 8)

### 7.1 Production Deployment

#### Docker Configuration
```dockerfile
# Dockerfile
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN python manage.py collectstatic --noinput --clear

EXPOSE 8000

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "smartcare.wsgi:application"]
```

#### Production Environment Variables
```bash
# .env.production
SECRET_KEY=your-production-secret-key
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

DATABASE_URL=postgres://user:password@host:port/dbname
REDIS_URL=redis://host:port/db

VITE_API_BASE_URL=https://yourdomain.com/api

EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
SECURE_BROWSER_XSS_FILTER=True
SECURE_CONTENT_TYPE_NOSNIFF=True
SECURE_HSTS_SECONDS=31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS=True
SECURE_HSTS_PRELOAD=True
```

### 7.2 Monitoring Setup

#### Health Check Endpoint
```python
# apps/health/views.py
from django.http import JsonResponse
from django.views import View
from django.db import connection
from redis import Redis
import requests
import os
from django.utils import timezone

class HealthCheckView(View):
    def get(self, request):
        health_status = {
            'status': 'healthy',
            'timestamp': timezone.now().isoformat(),
            'services': {}
        }
        
        # Check database
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                health_status['services']['database'] = 'healthy'
        except Exception as e:
            health_status['services']['database'] = f'unhealthy: {str(e)}'
            health_status['status'] = 'unhealthy'
        
        # Check Redis
        try:
            redis_client = Redis.from_url(os.environ.get('REDIS_URL', 'redis://localhost:6379/0'))
            redis_client.ping()
            health_status['services']['redis'] = 'healthy'
        except Exception as e:
            health_status['services']['redis'] = f'unhealthy: {str(e)}'
            health_status['status'] = 'unhealthy'
        
        # Check external services
        try:
            response = requests.get('https://api.sendgrid.com/v3/user/profile', timeout=5)
            health_status['services']['email'] = 'healthy' if response.status_code == 200 else 'unhealthy'
        except Exception as e:
            health_status['services']['email'] = f'unhealthy: {str(e)}'
        
        status_code = 200 if health_status['status'] == 'healthy' else 503
        return JsonResponse(health_status, status=status_code)
```

#### Monitoring Dashboard
```typescript
// src/components/admin/MonitoringDashboard.tsx
import React, { useState, useEffect } from 'react';
import { Card, Row, Col, Statistic, Progress, Alert } from 'antd';
import { ApiOutlined, DatabaseOutlined, CloudOutlined } from '@ant-design/icons';

const MonitoringDashboard: React.FC = () => {
    const [healthStatus, setHealthStatus] = useState<any>(null);
    const [metrics, setMetrics] = useState<any>(null);
    
    useEffect(() => {
        const fetchHealth = async () => {
            try {
                const response = await fetch('/health/');
                const data = await response.json();
                setHealthStatus(data);
            } catch (error) {
                console.error('Failed to fetch health status:', error);
            }
        };
        
        fetchHealth();
        const interval = setInterval(fetchHealth, 30000); // Update every 30 seconds
        
        return () => clearInterval(interval);
    }, []);
    
    const getHealthColor = (status: string) => {
        if (status === 'healthy') return 'green';
        if (status === 'unhealthy') return 'red';
        return 'orange';
    };
    
    return (
        <div className="monitoring-dashboard">
            <h2>Системный мониторинг</h2>
            
            {healthStatus && (
                <>
                    <Row gutter={[16, 16]}>
                        <Col span={6}>
                            <Card>
                                <Statistic
                                    title="Общий статус"
                                    value={healthStatus.status}
                                    valueStyle={{ color: getHealthColor(healthStatus.status) }}
                                    prefix={<ApiOutlined />}
                                />
                            </Card>
                        </Col>
                        <Col span={6}>
                            <Card>
                                <Statistic
                                    title="Время работы"
                                    value={healthStatus.timestamp}
                                    prefix={<DatabaseOutlined />}
                                />
                            </Card>
                        </Col>
                        <Col span={6}>
                            <Card>
                                <Statistic
                                    title="Сервисы"
                                    value={Object.keys(healthStatus.services).length}
                                    prefix={<CloudOutlined />}
                                />
                            </Card>
                        </Col>
                    </Row>
                    
                    <Row gutter={[16, 16]} style={{ marginTop: '16px' }}>
                        {Object.entries(healthStatus.services).map(([service, status]) => (
                            <Col span={6} key={service}>
                                <Card>
                                    <Statistic
                                        title={service}
                                        value={status as string}
                                        valueStyle={{ color: getHealthColor(status as string) }}
                                    />
                                    <Progress 
                                        percent={status === 'healthy' ? 100 : status === 'unhealthy' ? 0 : 50}
                                        status={status === 'healthy' ? 'active' : 'exception'}
                                    />
                                </Card>
                            </Col>
                        ))}
                    </Row>
                    
                    {healthStatus.status !== 'healthy' && (
                        <Alert
                            message="Предупреждение"
                            description="Некоторые сервисы работают нестабильно"
                            type="warning"
                            showIcon
                            style={{ marginTop: '16px' }}
                        />
                    )}
                </>
            )}
        </div>
    );
};

export default MonitoringDashboard;
```

## Project Timeline and Milestones

### Week 1-2: Foundation
- [ ] Project structure setup
- [ ] Development environment configuration
- [ ] Basic Django and React setup
- [ ] Version control setup (Git)

### Week 2-3: Core Models
- [ ] Custom User model implementation
- [ ] Kindergarten, Group, Child models
- [ ] Database migrations
- [ ] Basic API serializers

### Week 3-4: API Development
- [ ] REST API endpoints
- [ ] Authentication and authorization
- [ ] Role-based permissions
- [ ] API documentation

### Week 4-6: Frontend Implementation
- [ ] React application structure
- [ ] State management setup
- [ ] Core components development
- [ ] Routing and navigation
- [ ] Internationalization

### Week 6-7: Advanced Features
- [ ] Real-time features (WebSocket)
- [ ] Advanced UI components
- [ ] Data visualization
- [ ] File upload functionality

### Week 7-8: Testing and Deployment
- [ ] Unit and integration tests
- [ ] Performance testing
- [ ] Security testing
- [ ] Production deployment
- [ ] Monitoring setup

## Success Criteria

### Functional Requirements
- [ ] User registration and authentication system
- [ ] Multi-role access control
- [ ] Kindergarten management
- [ ] Child and group management
- [ ] Attendance tracking
- [ ] Schedule and menu management
- [ ] Online application system
- [ ] Bilingual interface (RU/UZ)

### Non-Functional Requirements
- [ ] Response time < 2 seconds for 95% of requests
- [ ] 99.5% uptime availability
- [ ] Support for 1000+ concurrent users
- [ ] Data encryption at rest and in transit
- [ ] Comprehensive logging and monitoring
- [ ] Automated backup and recovery

### Quality Metrics
- [ ] Code coverage > 80%
- [ ] Zero critical security vulnerabilities
- [ ] PageSpeed score > 90
- [ ] Accessibility compliance (WCAG 2.1 AA)
- [ ] Mobile responsiveness

This implementation plan provides a comprehensive roadmap for developing the SMARTCARE application with clear milestones, timelines, and success criteria to ensure project success.