from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date
from functools import wraps
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'swizosoft-taskmanager-secret-2025'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///taskmanager.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ─────────────────────────── MODELS ───────────────────────────

class User(db.Model):
    id       = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80),  unique=True, nullable=False)
    email    = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    tasks    = db.relationship('Task', backref='owner', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<User {self.username}>'


class Task(db.Model):
    id          = db.Column(db.Integer, primary_key=True)
    title       = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default='')
    status      = db.Column(db.String(20), default='Pending')        # Pending | In Progress | Done
    priority    = db.Column(db.String(10), default='Medium')         # Low | Medium | High
    due_date    = db.Column(db.Date, nullable=True)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at  = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user_id     = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    def is_overdue(self):
        return self.due_date and self.due_date < date.today() and self.status != 'Done'

    def __repr__(self):
        return f'<Task {self.title}>'


# ─────────────────────────── HELPERS ───────────────────────────

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def get_current_user():
    if 'user_id' in session:
        return User.query.get(session['user_id'])
    return None


# ─────────────────────────── AUTH ROUTES ───────────────────────────

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email    = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm  = request.form.get('confirm_password', '')

        # Validation
        if not username or not email or not password:
            flash('All fields are required.', 'danger')
            return render_template('register.html')

        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
            return render_template('register.html')

        if User.query.filter_by(username=username).first():
            flash('Username already taken.', 'danger')
            return render_template('register.html')

        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return render_template('register.html')

        user = User(
            username=username,
            email=email,
            password=generate_password_hash(password)
        )
        db.session.add(user)
        db.session.commit()
        flash('Account created! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            session['user_id']   = user.id
            session['username']  = user.username
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))


# ─────────────────────────── TASK ROUTES ───────────────────────────

@app.route('/dashboard')
@login_required
def dashboard():
    user         = get_current_user()
    status_filter   = request.args.get('status', 'All')
    priority_filter = request.args.get('priority', 'All')
    sort_by      = request.args.get('sort', 'created_at')

    query = Task.query.filter_by(user_id=user.id)

    if status_filter != 'All':
        query = query.filter_by(status=status_filter)
    if priority_filter != 'All':
        query = query.filter_by(priority=priority_filter)

    if sort_by == 'due_date':
        query = query.order_by(Task.due_date.asc().nullslast())
    elif sort_by == 'priority':
        from sqlalchemy import case
        priority_order = case(
            (Task.priority == 'High',   1),
            (Task.priority == 'Medium', 2),
            (Task.priority == 'Low',    3),
        )
        query = query.order_by(priority_order)
    else:
        query = query.order_by(Task.created_at.desc())

    tasks = query.all()

    # Stats
    all_tasks    = Task.query.filter_by(user_id=user.id).all()
    total        = len(all_tasks)
    pending      = sum(1 for t in all_tasks if t.status == 'Pending')
    in_progress  = sum(1 for t in all_tasks if t.status == 'In Progress')
    done         = sum(1 for t in all_tasks if t.status == 'Done')
    overdue      = sum(1 for t in all_tasks if t.is_overdue())

    return render_template('dashboard.html',
        user=user, tasks=tasks,
        total=total, pending=pending, in_progress=in_progress,
        done=done, overdue=overdue,
        status_filter=status_filter, priority_filter=priority_filter, sort_by=sort_by
    )


@app.route('/task/new', methods=['GET', 'POST'])
@login_required
def new_task():
    user = get_current_user()

    if request.method == 'POST':
        title       = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        status      = request.form.get('status', 'Pending')
        priority    = request.form.get('priority', 'Medium')
        due_date_str = request.form.get('due_date', '')

        if not title:
            flash('Task title is required.', 'danger')
            return render_template('task_form.html', user=user, task=None, action='Create')

        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid date format.', 'danger')
                return render_template('task_form.html', user=user, task=None, action='Create')

        task = Task(
            title=title, description=description,
            status=status, priority=priority,
            due_date=due_date, user_id=user.id
        )
        db.session.add(task)
        db.session.commit()
        flash('Task created successfully!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('task_form.html', user=user, task=None, action='Create')


@app.route('/task/<int:task_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_task(task_id):
    user = get_current_user()
    task = Task.query.filter_by(id=task_id, user_id=user.id).first_or_404()

    if request.method == 'POST':
        title        = request.form.get('title', '').strip()
        description  = request.form.get('description', '').strip()
        status       = request.form.get('status', 'Pending')
        priority     = request.form.get('priority', 'Medium')
        due_date_str = request.form.get('due_date', '')

        if not title:
            flash('Task title is required.', 'danger')
            return render_template('task_form.html', user=user, task=task, action='Update')

        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid date format.', 'danger')
                return render_template('task_form.html', user=user, task=task, action='Update')

        task.title       = title
        task.description = description
        task.status      = status
        task.priority    = priority
        task.due_date    = due_date
        task.updated_at  = datetime.utcnow()
        db.session.commit()
        flash('Task updated successfully!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('task_form.html', user=user, task=task, action='Update')


@app.route('/task/<int:task_id>/delete', methods=['POST'])
@login_required
def delete_task(task_id):
    user = get_current_user()
    task = Task.query.filter_by(id=task_id, user_id=user.id).first_or_404()
    db.session.delete(task)
    db.session.commit()
    flash('Task deleted.', 'info')
    return redirect(url_for('dashboard'))


@app.route('/task/<int:task_id>/status', methods=['POST'])
@login_required
def update_status(task_id):
    user   = get_current_user()
    task   = Task.query.filter_by(id=task_id, user_id=user.id).first_or_404()
    status = request.form.get('status')
    if status in ['Pending', 'In Progress', 'Done']:
        task.status     = status
        task.updated_at = datetime.utcnow()
        db.session.commit()
        flash(f'Task marked as "{status}".', 'success')
    return redirect(url_for('dashboard'))


@app.route('/task/<int:task_id>')
@login_required
def view_task(task_id):
    user = get_current_user()
    task = Task.query.filter_by(id=task_id, user_id=user.id).first_or_404()
    return render_template('task_detail.html', user=user, task=task)


# ─────────────────────────── RUN ───────────────────────────

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
