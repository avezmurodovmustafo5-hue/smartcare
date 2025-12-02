# Django Models Design for SMARTCARE

## Custom User Model

### CustomUser (AbstractBaseUser)

**Fields:**
- `phone_number` (CharField, unique, max_length=15) - телефон в формате +998901234567
- `password` (CharField) - хэшированный пароль
- `first_name` (CharField, max_length=30)
- `last_name` (CharField, max_length=30)
- `role` (CharField, choices=[('ADMIN', 'Admin'), ('DIRECTOR', 'Director'), ('EDUCATOR', 'Educator'), ('PARENT', 'Parent')])
- `is_active` (BooleanField, default=True)
- `is_staff` (BooleanField, default=False)
- `date_joined` (DateTimeField, auto_now_add=True)
- `last_login` (DateTimeField, auto_now=True)

**Methods:**
- `get_full_name()` - возвращает полное имя
- `get_short_name()` - возвращает имя и фамилию
- `__str__()` - строковое представление

**Manager:**
- `CustomUserManager` с методами:
  - `create_user(phone_number, password, **extra_fields)`
  - `create_superuser(phone_number, password, **extra_fields)`

## Core Models

### 1. Kindergarten (Детский сад)

**Fields:**
```python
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
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    director = models.OneToOneField(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='kindergarten_director')
```

### 2. Group (Группа)

**Fields:**
```python
class Group(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название группы")
    kindergarten = models.ForeignKey(Kindergarten, on_delete=models.CASCADE, related_name='groups', verbose_name="Детский сад")
    educator = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='groups', verbose_name="Воспитатель")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['name', 'kindergarten']
```

### 3. ParentProfile (Профиль родителя)

**Fields:**
```python
class ParentProfile(models.Model):
    RELATION_TYPES = [
        ('FATHER', 'Отец'),
        ('MOTHER', 'Мать'),
    ]
    
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='parent_profile')
    relation_type = models.CharField(max_length=10, choices=RELATION_TYPES, verbose_name="Родство")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

### 4. Child (Ребенок)

**Fields:**
```python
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
```

### 5. ChildParent (Связь ребенок-родитель)

**Fields:**
```python
class ChildParent(models.Model):
    child = models.ForeignKey(Child, on_delete=models.CASCADE, verbose_name="Ребенок")
    parent = models.ForeignKey(CustomUser, on_delete=models.CASCADE, verbose_name="Родитель")
    relation_type = models.CharField(max_length=10, choices=ParentProfile.RELATION_TYPES, verbose_name="Родство")
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['child', 'parent']
```

### 6. OnlineApplication (Онлайн-заявка)

**Fields:**
```python
class OnlineApplication(models.Model):
    kindergarten = models.ForeignKey(Kindergarten, on_delete=models.CASCADE, related_name='applications', verbose_name="Детский сад")
    applicant_fio = models.CharField(max_length=200, verbose_name="ФИО заявителя")
    applicant_relation_type = models.CharField(max_length=10, choices=ParentProfile.RELATION_TYPES, verbose_name="Родство заявителя")
    child_fio = models.CharField(max_length=200, verbose_name="ФИО ребенка")
    child_gender = models.CharField(max_length=1, choices=Child.GENDER_CHOICES, verbose_name="Пол ребенка")
    child_dob = models.DateField(verbose_name="Дата рождения ребенка")
    contact_phone = models.CharField(max_length=15, verbose_name="Контактный телефон")
    application_date = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False, verbose_name="Прочитано")
    
    class Meta:
        ordering = ['-application_date']
```

## Attendance System

### 7. Attendance (Посещаемость)

**Fields:**
```python
class Attendance(models.Model):
    STATUS_CHOICES = [
        ('PRESENT', 'Присутствовал'),
        ('ABSENT', 'Отсутствовал'),
        ('CAME_BEFORE_LUNCH', 'Прибыл до обеда'),
        ('LEFT_AFTER_LUNCH', 'Убыл после обеда'),
    ]
    
    child = models.ForeignKey(Child, on_delete=models.CASCADE, related_name='attendance_records', verbose_name="Ребенок")
    date = models.DateField(verbose_name="Дата")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, verbose_name="Статус")
    reason = models.TextField(blank=True, verbose_name="Причина отсутствия")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['child', 'date']
        ordering = ['-date']
```

## Schedule & Menu System

### 8. DailySchedule (Расписание дня)

**Fields:**
```python
class DailySchedule(models.Model):
    SCHEDULE_TYPE_CHOICES = [
        ('WEEKDAY', 'День недели'),
        ('DATE', 'Конкретная дата'),
    ]
    
    kindergarten = models.ForeignKey(Kindergarten, on_delete=models.CASCADE, related_name='schedules', verbose_name="Детский сад")
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='schedules', verbose_name="Группа")
    schedule_type = models.CharField(max_length=10, choices=SCHEDULE_TYPE_CHOICES, verbose_name="Тип расписания")
    day_of_week = models.IntegerField(choices=[(i, i) for i in range(1, 8)], null=True, blank=True, verbose_name="День недели")
    date = models.DateField(null=True, blank=True, verbose_name="Дата")
    is_template = models.BooleanField(default=False, verbose_name="Шаблон")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['kindergarten', 'group', 'schedule_type', 'day_of_week', 'date']
```

### 9. ScheduleDetail (Детали расписания)

**Fields:**
```python
class ScheduleDetail(models.Model):
    schedule = models.ForeignKey(DailySchedule, on_delete=models.CASCADE, related_name='details', verbose_name="Расписание")
    start_time = models.TimeField(verbose_name="Начало")
    end_time = models.TimeField(verbose_name="Окончание")
    activity_name = models.CharField(max_length=200, verbose_name="Вид деятельности")
    
    class Meta:
        ordering = ['start_time']
```

### 10. Menu (Меню)

**Fields:**
```python
class Menu(models.Model):
    MENU_TYPE_CHOICES = [
        ('WEEKDAY', 'День недели'),
        ('DATE', 'Конкретная дата'),
    ]
    
    kindergarten = models.ForeignKey(Kindergarten, on_delete=models.CASCADE, related_name='menus', verbose_name="Детский сад")
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='menus', verbose_name="Группа")
    menu_type = models.CharField(max_length=10, choices=MENU_TYPE_CHOICES, verbose_name="Тип меню")
    day_of_week = models.IntegerField(choices=[(i, i) for i in range(1, 8)], null=True, blank=True, verbose_name="День недели")
    date = models.DateField(null=True, blank=True, verbose_name="Дата")
    is_template = models.BooleanField(default=False, verbose_name="Шаблон")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['kindergarten', 'group', 'menu_type', 'day_of_week', 'date']
```

### 11. MenuDetail (Детали меню)

**Fields:**
```python
class MenuDetail(models.Model):
    MEAL_TYPE_CHOICES = [
        ('BREAKFAST', 'Завтрак'),
        ('SNACK', 'Перекус'),
        ('LUNCH', 'Обед'),
        ('AFTERNOON_SNACK', 'Полдник'),
        ('DINNER', 'Ужин'),
    ]
    
    menu = models.ForeignKey(Menu, on_delete=models.CASCADE, related_name='details', verbose_name="Меню")
    meal_type = models.CharField(max_length=20, choices=MEAL_TYPE_CHOICES, verbose_name="Тип приема пищи")
    dish_names = models.CharField(max_length=500, verbose_name="Названия блюд")
    
    class Meta:
        ordering = ['get_meal_order']
    
    def get_meal_order(self):
        """Возвращает порядок приема пищи"""
        order = {
            'BREAKFAST': 1,
            'SNACK': 2,
            'LUNCH': 3,
            'AFTERNOON_SNACK': 4,
            'DINNER': 5,
        }
        return order.get(self.meal_type, 999)
```

## Database Relationships

### ER Diagram Relationships

```mermaid
erDiagram
    CUSTOM_USER ||--o{ KINDERGARTEN : "directs"
    CUSTOM_USER ||--o{ GROUP : "educates"
    CUSTOM_USER ||--|| PARENT_PROFILE : "has"
    CUSTOM_USER ||--o{ CHILD_PARENT : "is"
    CHILD_PARENT }o--|| CHILD : "parent_of"
    KINDERGARTEN ||--o{ GROUP : "contains"
    KINDERGARTEN ||--o{ ONLINE_APPLICATION : "receives"
    KINDERGARTEN ||--o{ DAILY_SCHEDULE : "has"
    KINDERGARTEN ||--o{ MENU : "has"
    GROUP ||--o{ CHILD : "contains"
    GROUP ||--o{ DAILY_SCHEDULE : "has"
    GROUP ||--o{ MENU : "has"
    CHILD ||--o{ ATTENDANCE : "has"
    DAILY_SCHEDULE ||--o{ SCHEDULE_DETAIL : "contains"
    MENU ||--o{ MENU_DETAIL : "contains"
    
    CUSTOM_USER {
        string phone_number PK
        string password
        string first_name
        string last_name
        string role
        boolean is_active
        boolean is_staff
        datetime date_joined
        datetime last_login
    }
    
    KINDERGARTEN {
        int id PK
        string name
        string type
        string license_number UK
        date license_expiry_date
        string region
        string city
        string district
        string street
        string house
        string landmark
        string location
        string working_hours
        int meals_count
        string teaching_languages
        text extra_circles
        text comment
        boolean is_active
        datetime created_at
        datetime updated_at
        int director_id FK
    }
    
    GROUP {
        int id PK
        string name
        int kindergarten_id FK
        int educator_id FK
        datetime created_at
        datetime updated_at
    }
    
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
        int user_id UK FK
        string relation_type
        datetime created_at
        datetime updated_at
    }
    
    CHILD_PARENT {
        int child_id FK
        int parent_id FK
        string relation_type
        datetime created_at
    }
    
    ONLINE_APPLICATION {
        int id PK
        int kindergarten_id FK
        string applicant_fio
        string applicant_relation_type
        string child_fio
        string child_gender
        date child_dob
        string contact_phone
        datetime application_date
        boolean is_read
    }
    
    ATTENDANCE {
        int id PK
        int child_id FK
        date date
        string status
        text reason
        datetime created_at
        datetime updated_at
    }
    
    DAILY_SCHEDULE {
        int id PK
        int kindergarten_id FK
        int group_id FK
        string schedule_type
        int day_of_week
        date date
        boolean is_template
        datetime created_at
        datetime updated_at
    }
    
    SCHEDULE_DETAIL {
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
        datetime created_at
        datetime updated_at
    }
    
    MENU_DETAIL {
        int id PK
        int menu_id FK
        string meal_type
        string dish_names
    }
```

## Data Validation Rules

### Phone Number Format
- Format: +998XXYYYYYYY
- Validation: Regex pattern `^\+998\d{9}$`

### Date Validation
- License expiry date > current date
- Child DOB < current date
- Application date auto-generated

### Unique Constraints
- Phone number unique across users
- License number unique across kindergartens
- Child-parent relationship unique
- Attendance record unique per child per date
- Schedule unique per kindergarten/group/day_type
- Menu unique per kindergarten/group/day_type

### Business Rules
- Child must be assigned to a group before adding to attendance
- Parents must be created before linking to child
- Kindergarten must have a director (optional constraint)
- Schedule and menu details must be in chronological order
- Meal count must match menu details count