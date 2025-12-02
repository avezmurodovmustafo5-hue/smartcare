# React Frontend Architecture for SMARTCARE

## Frontend Architecture Overview

```mermaid
graph TB
    subgraph "Application Layer"
        A[App.tsx] --> B[Router]
        B --> C[Auth Routes]
        B --> D[Public Routes]
        B --> E[Protected Routes]
    end
    
    subgraph "Layout Components"
        F[AuthLayout]
        G[PublicLayout]
        H[AdminLayout]
        I[DirectorLayout]
        J[EducatorLayout]
        K[ParentLayout]
    end
    
    subgraph "Page Components"
        L[LoginPage]
        M[LandingPage]
        N[KindergartenList]
        O[OnlineEnrollmentForm]
        P[AdminDashboard]
        Q[KindergartenManagement]
        R[OnlineApplicationsList]
        S[DirectorDashboard]
        T[GroupManagement]
        U[EducatorDashboard]
        V[AttendanceManagement]
        W[ParentDashboard]
        X[ChildInfo]
    end
    
    subgraph "Shared Components"
        Y[Header]
        Z[Footer]
        AA[SideNavigation]
        BB[DataTable]
        CC[ModalForm]
        DD[LocalizationSwitcher]
        EE[LoadingSpinner]
        FF[ErrorBoundary]
    end
    
    subgraph "State Management"
        GG[Redux Store]
        HH[Auth Slice]
        II[UI Slice]
        JJ[Data Slice]
    end
    
    subgraph "Services"
        KK[API Service]
        LL[Auth Service]
        MM[Localization Service]
    end
    
    A --> GG
    A --> KK
    
    C --> F
    D --> G
    E --> H
    E --> I
    E --> J
    E --> K
    
    F --> L
    G --> M
    G --> N
    G --> O
    H --> P
    H --> Q
    H --> R
    I --> S
    I --> T
    J --> U
    J --> V
    K --> W
    K --> X
    
    M --> Y
    P --> Y
    S --> Y
    U --> Y
    W --> Y
    
    P --> AA
    S --> AA
    U --> AA
    W --> AA
    
    GG --> HH
    GG --> II
    GG --> JJ
    
    KK --> LL
    KK --> MM
```

## Project Structure

```
frontend/
├── public/
│   ├── index.html
│   ├── manifest.json
│   └── assets/
│       ├── images/
│       └── icons/
├── src/
│   ├── components/
│   │   ├── common/
│   │   │   ├── Header/
│   │   │   ├── Footer/
│   │   │   ├── SideNavigation/
│   │   │   ├── DataTable/
│   │   │   ├── ModalForm/
│   │   │   ├── LoadingSpinner/
│   │   │   ├── ErrorBoundary/
│   │   │   └── LocalizationSwitcher/
│   │   ├── auth/
│   │   │   ├── LoginForm/
│   │   │   └── ForgotPasswordForm/
│   │   ├── public/
│   │   │   ├── LandingPage/
│   │   │   ├── KindergartenList/
│   │   │   └── OnlineEnrollmentForm/
│   │   ├── admin/
│   │   │   ├── Dashboard/
│   │   │   ├── KindergartenManagement/
│   │   │   └── OnlineApplicationsList/
│   │   ├── director/
│   │   │   ├── Dashboard/
│   │   │   └── GroupManagement/
│   │   ├── educator/
│   │   │   ├── Dashboard/
│   │   │   └── AttendanceManagement/
│   │   └── parent/
│   │       ├── Dashboard/
│   │       └── ChildInfo/
│   ├── pages/
│   │   ├── AuthPage.tsx
│   │   ├── PublicPage.tsx
│   │   ├── AdminPage.tsx
│   │   ├── DirectorPage.tsx
│   │   ├── EducatorPage.tsx
│   │   └── ParentPage.tsx
│   ├── layouts/
│   │   ├── AuthLayout.tsx
│   │   ├── PublicLayout.tsx
│   │   ├── AdminLayout.tsx
│   │   ├── DirectorLayout.tsx
│   │   ├── EducatorLayout.tsx
│   │   └── ParentLayout.tsx
│   ├── services/
│   │   ├── api.ts
│   │   ├── auth.ts
│   │   └── localization.ts
│   ├── store/
│   │   ├── index.ts
│   │   ├── slices/
│   │   │   ├── auth.ts
│   │   │   ├── ui.ts
│   │   │   └── data.ts
│   │   └── middleware/
│   │       └── authMiddleware.ts
│   ├── hooks/
│   │   ├── useAuth.ts
│   │   ├── usePermissions.ts
│   │   └── useApi.ts
│   ├── utils/
│   │   ├── validators.ts
│   │   ├── formatters.ts
│   │   └── helpers.ts
│   ├── i18n/
│   │   ├── index.ts
│   │   ├── ru.json
│   │   └── uz.json
│   ├── types/
│   │   ├── auth.ts
│   │   ├── user.ts
│   │   ├── kindergarten.ts
│   │   ├── child.ts
│   │   └── attendance.ts
│   ├── styles/
│   │   ├── globals.css
│   │   ├── variables.css
│   │   └── components/
│   ├── router/
│   │   └── index.tsx
│   ├── App.tsx
│   └── main.tsx
├── package.json
├── vite.config.ts
└── tsconfig.json
```

## Component Architecture

### 1. Layout Components

#### AuthLayout
```typescript
interface AuthLayoutProps {
    children: React.ReactNode;
}

const AuthLayout: React.FC<AuthLayoutProps> = ({ children }) => {
    return (
        <div className="auth-layout">
            <Header showAuthButtons={false} />
            <main className="auth-content">
                {children}
            </main>
            <Footer />
        </div>
    );
};
```

#### AdminLayout
```typescript
interface AdminLayoutProps {
    children: React.ReactNode;
}

const AdminLayout: React.FC<AdminLayoutProps> = ({ children }) => {
    const { user } = useAuth();
    
    return (
        <div className="admin-layout">
            <Header 
                user={user}
                showLanguageSwitcher={true}
            />
            <div className="admin-container">
                <SideNavigation role="ADMIN" />
                <main className="admin-content">
                    {children}
                </main>
            </div>
            <Footer />
        </div>
    );
};
```

### 2. Page Components

#### LandingPage
```typescript
const LandingPage: React.FC = () => {
    const { t } = useTranslation();
    const [kindergartens, setKindergartens] = useState<Kindergarten[]>([]);
    const [loading, setLoading] = useState(true);
    const [filters, setFilters] = useState({
        region: '',
        city: '',
        type: ''
    });

    useEffect(() => {
        loadKindergartens();
    }, [filters]);

    const loadKindergartens = async () => {
        setLoading(true);
        try {
            const data = await api.get('/api/kindergartens/', { params: filters });
            setKindergartens(data.results);
        } catch (error) {
            console.error('Failed to load kindergartens:', error);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="landing-page">
            <HeroSection />
            <FilterSection 
                filters={filters}
                onFiltersChange={setFilters}
            />
            <KindergartenGrid 
                kindergartens={kindergartens}
                loading={loading}
            />
            <OnlineEnrollmentSection />
        </div>
    );
};
```

#### AdminDashboard
```typescript
const AdminDashboard: React.FC = () => {
    const { t } = useTranslation();
    const [stats, setStats] = useState<DashboardStats | null>(null);
    const [recentApplications, setRecentApplications] = useState<OnlineApplication[]>([]);

    useEffect(() => {
        loadDashboardData();
    }, []);

    const loadDashboardData = async () => {
        try {
            const [statsData, applicationsData] = await Promise.all([
                api.get('/api/admin/stats/'),
                api.get('/api/online-applications/?is_read=false&limit=5')
            ]);
            
            setStats(statsData);
            setRecentApplications(applicationsData.results);
        } catch (error) {
            console.error('Failed to load dashboard data:', error);
        }
    };

    return (
        <div className="admin-dashboard">
            <PageHeader 
                title={t('dashboard.title')}
                breadcrumbs={[
                    { label: t('dashboard.home'), path: '/admin' },
                    { label: t('dashboard.title'), path: '/admin/dashboard' }
                ]}
            />
            
            <StatsGrid stats={stats} />
            
            <div className="dashboard-content">
                <RecentApplications 
                    applications={recentApplications}
                    onMarkAsRead={handleMarkAsRead}
                />
                
                <QuickActions />
            </div>
        </div>
    );
};
```

### 3. Shared Components

#### DataTable
```typescript
interface DataTableProps<T> {
    columns: Column<T>[];
    data: T[];
    loading?: boolean;
    pagination?: PaginationConfig;
    onRowClick?: (row: T) => void;
    actions?: ActionConfig<T>[];
    selectable?: boolean;
    onSelectionChange?: (selected: T[]) => void;
}

const DataTable = <T extends { id: number }>({
    columns,
    data,
    loading = false,
    pagination,
    onRowClick,
    actions,
    selectable = false,
    onSelectionChange
}: DataTableProps<T>) => {
    const [selectedRows, setSelectedRows] = useState<number[]>([]);
    
    const handleRowSelect = (id: number, isSelected: boolean) => {
        if (isSelected) {
            setSelectedRows(prev => [...prev, id]);
        } else {
            setSelectedRows(prev => prev.filter(rowId => rowId !== id));
        }
    };

    useEffect(() => {
        if (onSelectionChange) {
            onSelectionChange(data.filter(row => selectedRows.includes(row.id)));
        }
    }, [selectedRows, data]);

    return (
        <div className="data-table">
            {selectable && (
                <div className="table-actions">
                    <Button 
                        variant="outlined"
                        onClick={() => setSelectedRows([])}
                        disabled={selectedRows.length === 0}
                    >
                        {t('common.clearSelection')}
                    </Button>
                    <span className="selection-info">
                        {t('common.selectedRows', { count: selectedRows.length })}
                    </span>
                </div>
            )}
            
            <table>
                <thead>
                    <tr>
                        {selectable && <th></th>}
                        {columns.map(column => (
                            <th key={column.key}>{column.title}</th>
                        ))}
                        {actions && <th>{t('common.actions')}</th>}
                    </tr>
                </thead>
                <tbody>
                    {loading ? (
                        <tr>
                            <td colSpan={columns.length + (actions ? 1 : 0)}>
                                <LoadingSpinner />
                            </td>
                        </tr>
                    ) : data.length === 0 ? (
                        <tr>
                            <td colSpan={columns.length + (actions ? 1 : 0)}>
                                {t('common.noData')}
                            </td>
                        </tr>
                    ) : (
                        data.map(row => (
                            <tr 
                                key={row.id}
                                onClick={() => onRowClick?.(row)}
                                className={onRowClick ? 'clickable' : ''}
                            >
                                {selectable && (
                                    <td>
                                        <Checkbox
                                            checked={selectedRows.includes(row.id)}
                                            onChange={(e) => handleRowSelect(row.id, e.target.checked)}
                                        />
                                    </td>
                                )}
                                {columns.map(column => (
                                    <td key={column.key}>
                                        {column.render ? column.render(row) : row[column.key]}
                                    </td>
                                ))}
                                {actions && (
                                    <td>
                                        <ActionMenu actions={actions} row={row} />
                                    </td>
                                )}
                            </tr>
                        ))
                    )}
                </tbody>
            </table>
            
            {pagination && (
                <Pagination 
                    current={pagination.current}
                    total={pagination.total}
                    pageSize={pagination.pageSize}
                    onChange={pagination.onChange}
                />
            )}
        </div>
    );
};
```

#### ModalForm
```typescript
interface ModalFormProps<T> {
    open: boolean;
    title: string;
    initialValues?: Partial<T>;
    fields: FormField<T>[];
    onSubmit: (values: T) => Promise<void>;
    onClose: () => void;
    validationSchema?: Yup.Schema<T>;
}

const ModalForm = <T extends { id?: number }>({
    open,
    title,
    initialValues,
    fields,
    onSubmit,
    onClose,
    validationSchema
}: ModalFormProps<T>) => {
    const [loading, setLoading] = useState(false);
    const [errors, setErrors] = useState<Record<string, string>>({});

    const handleSubmit = async (values: T) => {
        setLoading(true);
        setErrors({});
        
        try {
            await onSubmit(values);
            onClose();
        } catch (error: any) {
            if (error.response?.data?.errors) {
                setErrors(error.response.data.errors);
            }
        } finally {
            setLoading(false);
        }
    };

    if (!open) return null;

    return (
        <Modal open={open} onClose={onClose}>
            <div className="modal-form">
                <div className="modal-header">
                    <h3>{title}</h3>
                    <Button variant="text" onClick={onClose}>
                        <CloseIcon />
                    </Button>
                </div>
                
                <Formik
                    initialValues={initialValues || {} as T}
                    validationSchema={validationSchema}
                    onSubmit={handleSubmit}
                >
                    {({ handleSubmit, values, errors, touched }) => (
                        <form onSubmit={handleSubmit}>
                            <div className="form-fields">
                                {fields.map(field => (
                                    <FormField
                                        key={field.name}
                                        field={field}
                                        value={values[field.name]}
                                        error={errors[field.name]}
                                        touched={touched[field.name]}
                                    />
                                ))}
                            </div>
                            
                            <div className="modal-actions">
                                <Button type="submit" loading={loading}>
                                    {initialValues ? t('common.update') : t('common.create')}
                                </Button>
                                <Button variant="outlined" onClick={onClose}>
                                    {t('common.cancel')}
                                </Button>
                            </div>
                        </form>
                    )}
                </Formik>
            </div>
        </Modal>
    );
};
```

## State Management

### Redux Store Structure
```typescript
interface RootState {
    auth: {
        user: User | null;
        isAuthenticated: boolean;
        loading: boolean;
        error: string | null;
    };
    ui: {
        language: 'ru' | 'uz';
        theme: 'light' | 'dark';
        loading: boolean;
        notifications: Notification[];
    };
    data: {
        kindergartens: Kindergarten[];
        children: Child[];
        attendance: AttendanceRecord[];
        schedules: DailySchedule[];
        menus: Menu[];
        loading: {
            kindergartens: boolean;
            children: boolean;
            attendance: boolean;
        };
    };
}
```

### Auth Slice
```typescript
const authSlice = createSlice({
    name: 'auth',
    initialState: {
        user: null,
        isAuthenticated: false,
        loading: false,
        error: null
    },
    reducers: {
        loginStart: (state) => {
            state.loading = true;
            state.error = null;
        },
        loginSuccess: (state, action) => {
            state.user = action.payload;
            state.isAuthenticated = true;
            state.loading = false;
            state.error = null;
        },
        loginFailure: (state, action) => {
            state.loading = false;
            state.error = action.payload;
        },
        logout: (state) => {
            state.user = null;
            state.isAuthenticated = false;
            state.error = null;
        }
    }
});

export const { loginStart, loginSuccess, loginFailure, logout } = authSlice.actions;
export default authSlice.reducer;
```

### Data Slice
```typescript
const dataSlice = createSlice({
    name: 'data',
    initialState: {
        kindergartens: [],
        children: [],
        attendance: [],
        schedules: [],
        menus: [],
        loading: {
            kindergartens: false,
            children: false,
            attendance: false
        }
    },
    reducers: {
        setKindergartens: (state, action) => {
            state.kindergartens = action.payload;
        },
        setChildren: (state, action) => {
            state.children = action.payload;
        },
        setAttendance: (state, action) => {
            state.attendance = action.payload;
        },
        setLoading: (state, action) => {
            state.loading = { ...state.loading, ...action.payload };
        }
    }
});
```

## API Service

### Axios Configuration
```typescript
const api = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api',
    headers: {
        'Content-Type': 'application/json',
    },
});

// Request interceptor for auth tokens
api.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('access_token');
        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
    },
    (error) => {
        return Promise.reject(error);
    }
);

// Response interceptor for token refresh
api.interceptors.response.use(
    (response) => response,
    async (error) => {
        if (error.response?.status === 401) {
            try {
                const refreshToken = localStorage.getItem('refresh_token');
                if (refreshToken) {
                    const response = await axios.post('/api/auth/refresh/', {
                        refresh_token: refreshToken
                    });
                    
                    localStorage.setItem('access_token', response.data.access_token);
                    
                    // Retry original request
                    error.config.headers.Authorization = `Bearer ${response.data.access_token}`;
                    return axios.request(error.config);
                }
            } catch (refreshError) {
                // Redirect to login
                store.dispatch(logout());
                window.location.href = '/login';
            }
        }
        return Promise.reject(error);
    }
);
```

### API Endpoints
```typescript
export const authAPI = {
    login: (credentials: LoginCredentials) => 
        api.post('/auth/login/', credentials),
    logout: (refreshToken: string) => 
        api.post('/auth/logout/', { refresh_token: refreshToken }),
    forgotPassword: (phoneNumber: string) => 
        api.post('/auth/forgot-password/', { phone_number: phoneNumber }),
    resetPassword: (data: ResetPasswordData) => 
        api.post('/auth/reset-password/', data),
};

export const kindergartenAPI = {
    getAll: (params?: any) => api.get('/kindergartens/', { params }),
    getById: (id: number) => api.get(`/kindergartens/${id}/`),
    create: (data: Kindergarten) => api.post('/kindergartens/', data),
    update: (id: number, data: Kindergarten) => api.put(`/kindergartens/${id}/`, data),
    delete: (id: number) => api.delete(`/kindergartens/${id}/`),
};

export const childAPI = {
    getAll: (params?: any) => api.get('/children/', { params }),
    getById: (id: number) => api.get(`/children/${id}/`),
    create: (data: Child) => api.post('/children/', data),
    update: (id: number, data: Child) => api.put(`/children/${id}/`, data),
    delete: (id: number) => api.delete(`/children/${id}/`),
};

export const attendanceAPI = {
    get: (params?: any) => api.get('/attendance/', { params }),
    create: (data: AttendanceRecord[]) => api.post('/attendance/', data),
    update: (id: number, data: AttendanceRecord) => api.put(`/attendance/${id}/`, data),
};
```

## Internationalization (i18n)

### i18n Configuration
```typescript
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

### Translation Files Structure
```json
// ru.json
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

### Localization Switcher Component
```typescript
const LocalizationSwitcher: React.FC = () => {
    const { i18n } = useTranslation();
    const currentLanguage = i18n.language;
    
    const languages = [
        { code: 'ru', name: 'Русский', flag: '🇷🇺' },
        { code: 'uz', name: 'Oʻzbek', flag: '🇺🇿' }
    ];

    const changeLanguage = (code: string) => {
        i18n.changeLanguage(code);
        localStorage.setItem('language', code);
    };

    return (
        <div className="language-switcher">
            {languages.map(lang => (
                <button
                    key={lang.code}
                    onClick={() => changeLanguage(lang.code)}
                    className={currentLanguage === lang.code ? 'active' : ''}
                    title={lang.name}
                >
                    {lang.flag}
                </button>
            ))}
        </div>
    );
};
```

## Routing System

### Route Configuration
```typescript
const routes = [
    {
        path: '/',
        element: <PublicLayout />,
        children: [
            { index: true, element: <LandingPage /> },
            { path: 'kindergartens', element: <KindergartenList /> },
            { path: 'enrollment', element: <OnlineEnrollmentForm /> }
        ]
    },
    {
        path: '/login',
        element: <AuthLayout />,
        children: [
            { index: true, element: <LoginPage /> }
        ]
    },
    {
        path: '/admin',
        element: <ProtectedRoute roles={['ADMIN']}><AdminLayout /></ProtectedRoute>,
        children: [
            { index: true, element: <AdminDashboard /> },
            { path: 'kindergartens', element: <KindergartenManagement /> },
            { path: 'applications', element: <OnlineApplicationsList /> },
            { path: 'children', element: <ChildrenManagement /> }
        ]
    },
    {
        path: '/director',
        element: <ProtectedRoute roles={['DIRECTOR']}><DirectorLayout /></ProtectedRoute>,
        children: [
            { index: true, element: <DirectorDashboard /> },
            { path: 'groups', element: <GroupManagement /> }
        ]
    },
    {
        path: '/educator',
        element: <ProtectedRoute roles={['EDUCATOR']}><EducatorLayout /></ProtectedRoute>,
        children: [
            { index: true, element: <EducatorDashboard /> },
            { path: 'attendance', element: <AttendanceManagement /> }
        ]
    },
    {
        path: '/parent',
        element: <ProtectedRoute roles={['PARENT']}><ParentLayout /></ProtectedRoute>,
        children: [
            { index: true, element: <ParentDashboard /> },
            { path: 'children/:id', element: <ChildInfo /> }
        ]
    },
    { path: '*', element: <NotFoundPage /> }
];
```

### Protected Route Component
```typescript
interface ProtectedRouteProps {
    children: React.ReactNode;
    roles?: UserRole[];
    fallback?: React.ReactNode;
}

const ProtectedRoute: React.FC<ProtectedRouteProps> = ({ 
    children, 
    roles = [], 
    fallback = <Navigate to="/login" replace />
}) => {
    const { user, isAuthenticated } = useAuth();
    
    if (!isAuthenticated || !user) {
        return <Navigate to="/login" replace />;
    }
    
    if (roles.length > 0 && !roles.includes(user.role)) {
        return fallback;
    }
    
    return <>{children}</>;
};
```

## Hooks

### useAuth Hook
```typescript
const useAuth = () => {
    const dispatch = useDispatch();
    const { user, isAuthenticated, loading, error } = useSelector((state: RootState) => state.auth);
    
    const login = async (credentials: LoginCredentials) => {
        dispatch(loginStart());
        try {
            const response = await authAPI.login(credentials);
            const { access_token, refresh_token, user } = response.data;
            
            localStorage.setItem('access_token', access_token);
            localStorage.setItem('refresh_token', refresh_token);
            
            dispatch(loginSuccess(user));
        } catch (error) {
            dispatch(loginFailure(error.response?.data?.error || 'Login failed'));
            throw error;
        }
    };
    
    const logout = () => {
        const refreshToken = localStorage.getItem('refresh_token');
        if (refreshToken) {
            authAPI.logout(refreshToken).catch(console.error);
        }
        
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        dispatch(logout());
    };
    
    return {
        user,
        isAuthenticated,
        loading,
        error,
        login,
        logout
    };
};
```

### usePermissions Hook
```typescript
const usePermissions = () => {
    const { user } = useAuth();
    
    const hasPermission = (permission: string, resource?: any) => {
        if (!user) return false;
        
        // Admin has all permissions
        if (user.role === 'ADMIN') return true;
        
        // Define permissions based on role and resource
        const permissions = {
            DIRECTOR: ['view:kindergarten', 'view:groups', 'view:children'],
            EDUCATOR: ['view:own_groups', 'manage:attendance'],
            PARENT: ['view:own_children']
        };
        
        return permissions[user.role]?.includes(permission) || false;
    };
    
    return { hasPermission };
};
```

### useApi Hook
```typescript
const useApi = <T>() => {
    const [data, setData] = useState<T | null>(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);
    
    const execute = useCallback(async (apiCall: Promise<AxiosResponse<T>>) => {
        setLoading(true);
        setError(null);
        
        try {
            const response = await apiCall;
            setData(response.data);
            return response.data;
        } catch (err: any) {
            setError(err.response?.data?.error || 'An error occurred');
            throw err;
        } finally {
            setLoading(false);
        }
    }, []);
    
    return { data, loading, error, execute };
};
```

## Styling System

### CSS-in-JS with Styled Components
```typescript
// variables.css
:root {
    --primary-color: #2563eb;
    --primary-hover: #1d4ed8;
    --secondary-color: #64748b;
    --success-color: #16a34a;
    --warning-color: #f59e0b;
    --danger-color: #dc2626;
    --text-primary: #0f172a;
    --text-secondary: #475569;
    --bg-primary: #ffffff;
    --bg-secondary: #f8fafc;
    --border-color: #e2e8f0;
    --shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

// Component styles
const Container = styled.div`
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 20px;
`;

const Button = styled.button<{ variant?: 'primary' | 'secondary' | 'danger' }>`
    padding: 10px 20px;
    border: none;
    border-radius: 8px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.2s ease;
    
    background-color: ${props => {
        switch (props.variant) {
            case 'secondary': return 'var(--secondary-color)';
            case 'danger': return 'var(--danger-color)';
            default: return 'var(--primary-color)';
        }
    }};
    
    &:hover {
        background-color: ${props => {
            switch (props.variant) {
                case 'secondary': return 'var(--primary-hover)';
                case 'danger': return '#b91c1c';
                default: return 'var(--primary-hover)';
            }
        }};
    }
`;
```

### Responsive Design
```css
/* Mobile first approach */
.container {
    width: 100%;
    padding: 16px;
}

/* Tablet */
@media (min-width: 768px) {
    .container {
        max-width: 720px;
        margin: 0 auto;
        padding: 24px;
    }
}

/* Desktop */
@media (min-width: 1024px) {
    .container {
        max-width: 1200px;
        padding: 32px;
    }
}
```

## Performance Optimization

### Code Splitting
```typescript
// Lazy loading for routes
const LazyComponent = React.lazy(() => import('./components/SomeComponent'));

// Suspense wrapper
const App = () => (
    <Suspense fallback={<div>Loading...</div>}>
        <Routes>
            <Route path="/lazy" element={<LazyComponent />} />
        </Routes>
    </Suspense>
);
```

### Memoization
```typescript
const ExpensiveComponent = ({ data, filters }) => {
    const filteredData = useMemo(() => {
        return data.filter(item => 
            filters.every(filter => 
                item[filter.key].includes(filter.value)
            )
        );
    }, [data, filters]);
    
    const handleClick = useCallback((id) => {
        // Handle click
    }, []);
    
    return (
        <div>
            {filteredData.map(item => (
                <Item key={item.id} data={item} onClick={handleClick} />
            ))}
        </div>
    );
};
```

### Virtualization for Long Lists
```typescript
import { FixedSizeList as List } from 'react-window';

const VirtualizedList = ({ items }) => (
    <List
        height={600}
        itemCount={items.length}
        itemSize={50}
        itemData={items}
    >
        {({ index, style, data }) => (
            <div style={style}>
                {data[index].name}
            </div>
        )}
    </List>
);
```

## Testing Strategy

### Unit Tests
```typescript
// Example test for a component
import { render, screen, fireEvent } from '@testing-library/react';
import LoginForm from './LoginForm';

describe('LoginForm', () => {
    it('should render login form', () => {
        render(<LoginForm />);
        expect(screen.getByLabelText(/phone/i)).toBeInTheDocument();
        expect(screen.getByLabelText(/password/i)).toBeInTheDocument();
    });
    
    it('should show error for invalid phone', async () => {
        render(<LoginForm />);
        const phoneInput = screen.getByLabelText(/phone/i);
        fireEvent.change(phoneInput, { target: { value: 'invalid' } });
        fireEvent.blur(phoneInput);
        
        expect(await screen.findByText(/invalid phone/i)).toBeInTheDocument();
    });
});
```

### Integration Tests
```typescript
// Test API integration
describe('API Integration', () => {
    it('should fetch kindergartens', async () => {
        const response = await api.get('/kindergartens/');
        expect(response.status).toBe(200);
        expect(Array.isArray(response.data.results)).toBe(true);
    });
});
```

### E2E Tests
```typescript
// Cypress test example
describe('User Authentication', () => {
    it('should login successfully', () => {
        cy.visit('/login');
        cy.get('[data-cy=phone-input]').type('+998901234567');
        cy.get('[data-cy=password-input]').type('password123');
        cy.get('[data-cy=login-button]').click();
        
        cy.url().should('include', '/admin');
        cy.get('[data-cy=user-menu]').should('be.visible');
    });
});
```

## Development Workflow

### Environment Setup
1. Install dependencies: `npm install`
2. Copy environment variables: `cp .env.example .env`
3. Start development server: `npm run dev`
4. Start backend server: `python manage.py runserver`

### Build Process
```json
{
    "scripts": {
        "dev": "vite",
        "build": "tsc && vite build",
        "preview": "vite preview",
        "test": "jest",
        "test:watch": "jest --watch",
        "lint": "eslint src --ext .ts,.tsx",
        "typecheck": "tsc --noEmit"
    }
}
```

### Deployment
```bash
# Build for production
npm run build

# Serve build files
npm run preview

# Deploy to server
scp -r dist/* user@server:/path/to/website
```

This comprehensive frontend architecture provides a solid foundation for building the SMARTCARE application with React, ensuring scalability, maintainability, and excellent user experience across all user roles.