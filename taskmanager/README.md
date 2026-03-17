# TaskFlow — Full Stack Task Manager

Django + MySQL + Bootstrap 5 Task Management App

## Setup

### 1. Install Dependencies
```
pip install -r requirements.txt
```

### 2. MySQL Setup
```sql
-- Run setup_db.sql in MySQL:
mysql -u root -p < setup_db.sql
```

### 3. Update settings.py
Edit `taskmanager/settings.py` and update the DATABASES config:
```python
'NAME': 'taskmanager_db',
'USER': 'root',         # or 'taskuser'
'PASSWORD': 'your_password',
'HOST': 'localhost',
'PORT': '3306',
```

### 4. Migrate & Run
```
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

### 5. Open
Visit: http://127.0.0.1:8000

## Features
- User Registration & Login
- Create, Edit, Delete Tasks
- Priority levels: Urgent, High, Medium, Low
- Status: To Do, In Progress, Done
- Custom Categories with color coding
- Filter by status, priority, category
- Search tasks
- Quick status toggle (checkbox)
- Dashboard stats
- Admin panel at /admin/
