from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from extensions import db
from models import User, Task
from datetime import datetime, date

auth = Blueprint('auth', __name__)
tasks = Blueprint('tasks', __name__)


# ── Auth routes ──────────────────────────────────────────────────────────────

@auth.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('tasks.dashboard'))
    return redirect(url_for('auth.login'))


@auth.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('tasks.dashboard'))
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')

        if not name or not email or not password:
            flash('All fields are required.', 'danger')
        elif password != confirm:
            flash('Passwords do not match.', 'danger')
        elif len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
        elif User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
        else:
            user = User(name=name, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            flash('Account created! Please log in.', 'success')
            return redirect(url_for('auth.login'))
    return render_template('register.html')


@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('tasks.dashboard'))
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page or url_for('tasks.dashboard'))
        flash('Invalid email or password.', 'danger')
    return render_template('login.html')


@auth.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))


# ── Task routes ───────────────────────────────────────────────────────────────

@tasks.route('/dashboard')
@login_required
def dashboard():
    search = request.args.get('search', '').strip()
    filter_status = request.args.get('status', '')
    filter_priority = request.args.get('priority', '')

    query = Task.query.filter_by(user_id=current_user.id)
    if search:
        query = query.filter(Task.title.ilike(f'%{search}%'))
    if filter_status:
        query = query.filter_by(status=filter_status)
    if filter_priority:
        query = query.filter_by(priority=filter_priority)

    all_tasks = query.order_by(Task.created_at.desc()).all()
    today = date.today()

    todo = [t for t in all_tasks if t.status == Task.STATUS_TODO]
    in_progress = [t for t in all_tasks if t.status == Task.STATUS_IN_PROGRESS]
    done = [t for t in all_tasks if t.status == Task.STATUS_DONE]

    total = len(all_tasks)
    overdue = sum(1 for t in all_tasks if t.due_date and t.due_date < today and t.status != Task.STATUS_DONE)

    return render_template(
        'dashboard.html',
        todo=todo, in_progress=in_progress, done=done,
        total=total, overdue=overdue, today=today,
        search=search, filter_status=filter_status, filter_priority=filter_priority
    )


@tasks.route('/task/new', methods=['GET', 'POST'])
@login_required
def new_task():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        status = request.form.get('status', Task.STATUS_TODO)
        priority = request.form.get('priority', Task.PRIORITY_MEDIUM)
        due_date_str = request.form.get('due_date', '')

        if not title:
            flash('Task title is required.', 'danger')
        else:
            due_date = None
            if due_date_str:
                try:
                    due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
                except ValueError:
                    flash('Invalid due date format.', 'danger')
                    return render_template('task_form.html', action='New', task=None)

            task = Task(
                user_id=current_user.id,
                title=title,
                description=description,
                status=status,
                priority=priority,
                due_date=due_date
            )
            db.session.add(task)
            db.session.commit()
            flash('Task created!', 'success')
            return redirect(url_for('tasks.dashboard'))
    return render_template('task_form.html', action='New', task=None)


@tasks.route('/task/<int:task_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_task(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        if not title:
            flash('Task title is required.', 'danger')
        else:
            task.title = title
            task.description = request.form.get('description', '').strip()
            task.status = request.form.get('status', task.status)
            task.priority = request.form.get('priority', task.priority)
            due_date_str = request.form.get('due_date', '')
            if due_date_str:
                try:
                    task.due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
                except ValueError:
                    flash('Invalid due date format.', 'danger')
                    return render_template('task_form.html', action='Edit', task=task)
            else:
                task.due_date = None
            task.updated_at = datetime.utcnow()
            db.session.commit()
            flash('Task updated!', 'success')
            return redirect(url_for('tasks.dashboard'))
    return render_template('task_form.html', action='Edit', task=task)


@tasks.route('/task/<int:task_id>/delete', methods=['POST'])
@login_required
def delete_task(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    db.session.delete(task)
    db.session.commit()
    flash('Task deleted.', 'info')
    return redirect(url_for('tasks.dashboard'))


@tasks.route('/task/<int:task_id>/status', methods=['POST'])
@login_required
def update_status(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    new_status = request.form.get('status')
    if new_status in (Task.STATUS_TODO, Task.STATUS_IN_PROGRESS, Task.STATUS_DONE):
        task.status = new_status
        task.updated_at = datetime.utcnow()
        db.session.commit()
    return redirect(url_for('tasks.dashboard'))
