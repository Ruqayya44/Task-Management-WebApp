# TaskFlow — Task Management Web App

A full-stack task management application built with Python Flask, SQLAlchemy, and Vanilla JS. Features a Kanban-style board, user authentication, priority badges, due-date warnings, and search/filter controls.

## Tech Stack

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![SQLite](https://img.shields.io/badge/SQLite-local-lightgrey)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-production-blue)

## Features

- Register / Login / Logout
- Create, edit, delete tasks
- Kanban columns: **To Do**, **In Progress**, **Done**
- Priority levels: Low / Medium / High (color-coded)
- Due dates with overdue warnings
- Quick status change from the board
- Search and filter by status / priority
- Dashboard summary cards
- Responsive dark-themed UI

## Local Setup

```bash
# 1. Clone the repo
git clone https://github.com/your-username/task-management-app.git
cd task-management-app

# 2. Create and activate a virtual environment
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env
# Edit .env and set your SECRET_KEY

# 5. Run the development server
python app.py
```

Open [http://localhost:5000](http://localhost:5000) in your browser.

## Deployment (Render / Railway)

1. Push the project to GitHub.
2. Create a new **Web Service** on [Render](https://render.com) or [Railway](https://railway.app).
3. Connect your GitHub repository.
4. Set the **build command**: `pip install -r requirements.txt`
5. Set the **start command**: `gunicorn app:app`
6. Add environment variables in the hosting dashboard:
   - `SECRET_KEY` — a long random string
   - `DATABASE_URL` — your PostgreSQL connection string
7. Deploy and open the live URL.

## Project Structure

```
task-management-app/
├── app.py              # Application factory
├── extensions.py       # db & login_manager instances
├── models.py           # User and Task SQLAlchemy models
├── routes.py           # Auth and task blueprints
├── requirements.txt
├── Procfile
├── .env.example
├── static/
│   ├── css/style.css
│   └── js/main.js
└── templates/
    ├── base.html
    ├── login.html
    ├── register.html
    ├── dashboard.html
    └── task_form.html
```

## Future Improvements

- Drag-and-drop Kanban cards
- Task comments / attachments
- Email reminders for due dates
- Team / shared workspaces
- Dark / light theme toggle

## Author

Built as a portfolio project. Feel free to fork and extend it.
