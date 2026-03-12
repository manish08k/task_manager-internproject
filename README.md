# TaskFlow — Flask Task Manager

**Internship Project | SWIZOSOFT (OPC) PRIVATE LIMITED**  
Developer: Manish Nalumachu (22RS1A0532)  
Stack: Full Stack Web Development Using Flask

---

## Features

- **User Authentication** — Register, Login, Logout with hashed passwords (Werkzeug)
- **Task CRUD** — Create, Read, Update, Delete tasks
- **Task Status** — Pending | In Progress | Done (quick inline update from dashboard)
- **Priority Levels** — High | Medium | Low (color-coded)
- **Due Dates** — Set deadlines with overdue detection
- **Dashboard** — Stats overview (total, pending, in progress, done, overdue)
- **Filter & Sort** — Filter by status/priority; sort by newest, due date, or priority
- **Responsive UI** — Works on desktop and mobile

---

## Tech Stack

| Layer     | Technology           |
|-----------|----------------------|
| Backend   | Python 3, Flask      |
| Database  | SQLite + SQLAlchemy  |
| Auth      | Werkzeug security    |
| Frontend  | Jinja2, CSS3, JS     |

---

## Project Structure

```
task_manager/
├── app.py                   # Main Flask application
├── requirements.txt
├── taskmanager.db           # Auto-generated SQLite database
├── static/
│   ├── css/style.css
│   └── js/main.js
└── templates/
    ├── base.html
    ├── login.html
    ├── register.html
    ├── dashboard.html
    ├── task_form.html       # Used for both Create and Edit
    └── task_detail.html
```

---

## Setup & Run

### 1. Clone / Extract the project

```bash
cd task_manager
```

### 2. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
python app.py
```

### 5. Open in browser

```
http://127.0.0.1:5000
```

---

## Usage

1. Register a new account
2. Log in with your credentials
3. Click **+ New Task** to create a task
4. Set title, description, priority, status, and due date
5. Use filters on the dashboard to sort/filter tasks
6. Click the **status dropdown** on a task card to quickly update status
7. Click the pencil icon to edit, trash icon to delete
8. Click a task title to view full details

---

## Database

SQLite database (`taskmanager.db`) is auto-created on first run via `db.create_all()`.

No manual migration needed.

---

*Developed during Two Months Internship at SWIZOSOFT (OPC) PRIVATE LIMITED*  
*April 01, 2025 – May 31, 2025*
