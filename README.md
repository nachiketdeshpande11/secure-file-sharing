# 🔐 VaultShare — Secure File Sharing System

A full-featured Django web application for secure file uploading, listing, downloading, and sharing.

---

## ✨ Features

- **Register & Login** — Secure user authentication with Django's built-in auth system
- **Upload Files** — Drag-and-drop file upload with type & size validation (max 50 MB)
- **My Files** — Grid view with search, filter by type, and sort options
- **Download Files** — Secure downloads with access logging & download count tracking
- **Delete Files** — Confirmation page before permanent deletion
- **Public Share Links** — Toggle files public/private; share via unique UUID token URLs
- **Dashboard** — Stats overview: total files, storage used, downloads, recent activity
- **Profile Page** — Account info and security status
- **Admin Panel** — Django admin for managing users, files, and access logs
- **Security** — UUID file paths, CSRF protection, login-required views, per-user file isolation

---

## 🚀 Quick Setup

### 1. Clone / Extract the project

```bash
cd secure_fileshare
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run migrations

```bash
python manage.py migrate
```

### 5. Create a superuser (admin access)

```bash
python manage.py createsuperuser
```

### 6. Start the development server

```bash
python manage.py runserver
```

### 7. Open in browser

```
http://127.0.0.1:8000/
```

---

## 📁 Project Structure

```
secure_fileshare/
├── manage.py
├── requirements.txt
├── media/                      # Uploaded files (auto-created)
│   └── uploads/
│       └── <user_id>/          # Per-user directories
├── fileshare/                  # Django project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── core/                       # Main app
    ├── models.py               # UploadedFile, FileAccessLog
    ├── views.py                # All view logic
    ├── forms.py                # Register, Login, Upload forms
    ├── urls.py                 # URL routing
    ├── admin.py                # Admin panel config
    ├── migrations/
    └── templates/core/
        ├── base.html           # Shared layout & nav
        ├── login.html
        ├── register.html
        ├── dashboard.html
        ├── file_list.html
        ├── upload.html
        ├── confirm_delete.html
        ├── shared_file.html    # Public share page
        └── profile.html
```

---

## 🌐 URL Routes

| URL | View | Description |
|-----|------|-------------|
| `/` | home | Redirects to dashboard or login |
| `/register/` | register_view | Create account |
| `/login/` | login_view | Sign in |
| `/logout/` | logout_view | Sign out |
| `/dashboard/` | dashboard | Stats overview |
| `/files/` | file_list | Browse & manage files |
| `/upload/` | upload_file | Upload new file |
| `/download/<uuid>/` | download_file | Download a file |
| `/delete/<uuid>/` | delete_file | Delete confirmation |
| `/toggle-public/<uuid>/` | toggle_public | Make public/private |
| `/share/<token>/` | shared_file | Public download page |
| `/profile/` | profile | Account info |
| `/admin/` | Django Admin | Admin panel |

---

## ⚙️ Configuration (settings.py)

```python
# Allowed file extensions
ALLOWED_UPLOAD_EXTENSIONS = ['.pdf', '.doc', '.docx', '.txt', '.csv',
                              '.xlsx', '.png', '.jpg', '.jpeg', '.gif',
                              '.zip', '.mp4', '.mp3']

# Max upload size (default: 50 MB)
MAX_UPLOAD_SIZE = 50 * 1024 * 1024
```

---

## 🔒 Security Notes

- Files are stored using UUID-based filenames to prevent guessing
- Each user's files are isolated in `/media/uploads/<user_id>/`
- All file views require login (`@login_required`)
- Share links use a separate random UUID token (not the file ID)
- Downloads are logged with IP address and timestamp
- CSRF protection is enabled on all forms
- File type and size validated server-side

---

## 🏭 Production Checklist

- [ ] Set `DEBUG = False` in settings.py
- [ ] Set a strong `SECRET_KEY` via environment variable
- [ ] Configure `ALLOWED_HOSTS` with your domain
- [ ] Use PostgreSQL instead of SQLite
- [ ] Configure proper `MEDIA_ROOT` and serve via nginx
- [ ] Set up HTTPS / SSL certificate
- [ ] Use environment variables for all secrets

---

## 📸 Pages

1. **Login** — Clean auth form with animated entry
2. **Register** — Full registration with name, email, password
3. **Dashboard** — 4 stat cards + recent files table
4. **My Files** — Searchable, filterable, sortable file grid with share/download/delete actions
5. **Upload** — Drag-and-drop zone with file preview and progress indicator
6. **Shared File** — Public download landing page
7. **Profile** — Account info + security checklist + stats
