from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime
from functools import wraps
import os

app = Flask(__name__)
app.secret_key = "placement_portal_secret_key_2024"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///placement.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'static', 'resumes')
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024

ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db = SQLAlchemy(app)

class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    name = db.Column(db.String(100), default='Admin')

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    branch = db.Column(db.String(50))
    cgpa = db.Column(db.Float)
    phone = db.Column(db.String(15))
    skills = db.Column(db.String(300))
    year = db.Column(db.String(10))
    resume_filename = db.Column(db.String(200))
    is_active = db.Column(db.Boolean, default=True)
    registered_at = db.Column(db.DateTime, default=datetime.utcnow)
    applications = db.relationship('Application', backref='student', lazy=True, cascade='all, delete-orphan')

class Company(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    industry = db.Column(db.String(100))
    website = db.Column(db.String(200))
    description = db.Column(db.Text)
    is_approved = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    registered_at = db.Column(db.DateTime, default=datetime.utcnow)
    drives = db.relationship('Drive', backref='company', lazy=True, cascade='all, delete-orphan')

class Drive(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    role = db.Column(db.String(100))
    package = db.Column(db.String(50))
    eligibility_cgpa = db.Column(db.Float)
    eligible_branches = db.Column(db.String(300))
    last_date = db.Column(db.String(50))
    drive_date = db.Column(db.String(50))
    status = db.Column(db.String(20), default='Pending')
    company_id = db.Column(db.Integer, db.ForeignKey('company.id'), nullable=False)
    applications = db.relationship('Application', backref='drive', lazy=True, cascade='all, delete-orphan')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey('drive.id'), nullable=False)
    status = db.Column(db.String(30), default='Applied')
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)

def login_required(role):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if session.get('role') != role:
                flash('Please login to continue.', 'error')
                return redirect(url_for('login'))
            return f(*args, **kwargs)
        return wrapper
    return decorator

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    total_students = Student.query.filter_by(is_active=True).count()
    total_companies = Company.query.filter_by(is_approved=True, is_active=True).count()
    total_drives = Drive.query.filter_by(status='Active').count()
    total_placed = Application.query.filter_by(status='Selected').count()
    return render_template('index.html', total_students=total_students,
                           total_companies=total_companies,
                           total_drives=total_drives, total_placed=total_placed)

@app.route('/register/student', methods=['GET', 'POST'])
def register_student():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')
        if not name or not email or not password:
            flash('All required fields must be filled.', 'error')
            return redirect(url_for('register_student'))
        if password != confirm:
            flash('Passwords do not match!', 'error')
            return redirect(url_for('register_student'))
        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'error')
            return redirect(url_for('register_student'))
        if Student.query.filter_by(email=email).first():
            flash('Email already registered!', 'error')
            return redirect(url_for('register_student'))
        cgpa_raw = request.form.get('cgpa')
        cgpa = None
        if cgpa_raw:
            try:
                cgpa = float(cgpa_raw)
                if not (0 <= cgpa <= 10):
                    flash('CGPA must be between 0 and 10.', 'error')
                    return redirect(url_for('register_student'))
            except ValueError:
                flash('Invalid CGPA value.', 'error')
                return redirect(url_for('register_student'))
        s = Student(name=name, email=email, password=generate_password_hash(password),
                    branch=request.form.get('branch'), cgpa=cgpa,
                    phone=request.form.get('phone'), year=request.form.get('year'),
                    skills=request.form.get('skills'))
        db.session.add(s)
        db.session.commit()
        flash('Registered successfully! Please login.', 'success')
        return redirect(url_for('login'))
    return render_template('register_student.html')

@app.route('/register/company', methods=['GET', 'POST'])
def register_company():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')
        if not name or not email or not password:
            flash('All required fields must be filled.', 'error')
            return redirect(url_for('register_company'))
        if password != confirm:
            flash('Passwords do not match!', 'error')
            return redirect(url_for('register_company'))
        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'error')
            return redirect(url_for('register_company'))
        if Company.query.filter_by(email=email).first():
            flash('Email already registered!', 'error')
            return redirect(url_for('register_company'))
        c = Company(name=name, email=email, password=generate_password_hash(password),
                    industry=request.form.get('industry'), website=request.form.get('website'),
                    description=request.form.get('description'), is_approved=False)
        db.session.add(c)
        db.session.commit()
        flash('Company registered! Awaiting admin approval before you can login.', 'success')
        return redirect(url_for('login'))
    return render_template('register_company.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        role = request.form.get('role')
        if not email or not password:
            flash('Please enter email and password.', 'error')
            return redirect(url_for('login'))
        if role == 'student':
            user = Student.query.filter_by(email=email).first()
            if user and check_password_hash(user.password, password):
                if not user.is_active:
                    flash('Your account has been deactivated. Contact admin.', 'error')
                    return redirect(url_for('login'))
                session['user_id'] = user.id
                session['user_name'] = user.name
                session['role'] = 'student'
                return redirect(url_for('student_dashboard'))
            flash('Invalid email or password.', 'error')
        elif role == 'company':
            user = Company.query.filter_by(email=email).first()
            if user and check_password_hash(user.password, password):
                if not user.is_active:
                    flash('Your account has been deactivated. Contact admin.', 'error')
                    return redirect(url_for('login'))
                if not user.is_approved:
                    flash('Your company registration is pending admin approval.', 'error')
                    return redirect(url_for('login'))
                session['user_id'] = user.id
                session['user_name'] = user.name
                session['role'] = 'company'
                return redirect(url_for('company_dashboard'))
            flash('Invalid email or password.', 'error')
        elif role == 'admin':
            admin = Admin.query.filter_by(email=email).first()
            if admin and check_password_hash(admin.password, password):
                session['user_id'] = admin.id
                session['user_name'] = admin.name
                session['role'] = 'admin'
                return redirect(url_for('admin_dashboard'))
            flash('Invalid admin credentials.', 'error')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('index'))

@app.route('/student/dashboard')
@login_required('student')
def student_dashboard():
    student = Student.query.get(session['user_id'])
    all_drives = Drive.query.filter_by(status='Active').all()
    my_applications = Application.query.filter_by(student_id=student.id).order_by(Application.applied_at.desc()).all()
    applied_drive_ids = [a.drive_id for a in my_applications]

    eligible_drives = []
    for drive in all_drives:
        # Check CGPA
        cgpa_ok = True
        if drive.eligibility_cgpa and student.cgpa:
            cgpa_ok = student.cgpa >= drive.eligibility_cgpa
        elif drive.eligibility_cgpa and not student.cgpa:
            cgpa_ok = False

        # Check branch
        branch_ok = True
        if drive.eligible_branches and student.branch:
            allowed = [b.strip().upper() for b in drive.eligible_branches.split(',')]
            branch_ok = student.branch.strip().upper() in allowed

        if cgpa_ok and branch_ok:
            eligible_drives.append(drive)

    placement_history = [a for a in my_applications if a.status in ('Selected', 'Rejected')]
    return render_template('student/dashboard.html', student=student,
                           eligible_drives=eligible_drives, my_applications=my_applications,
                           applied_drive_ids=applied_drive_ids, placement_history=placement_history)

@app.route('/student/apply/<int:drive_id>', methods=['POST'])
@login_required('student')
def apply_drive(drive_id):
    drive = Drive.query.get_or_404(drive_id)
    if drive.status != 'Active':
        flash('This drive is no longer accepting applications.', 'error')
        return redirect(url_for('student_dashboard'))
    already = Application.query.filter_by(student_id=session['user_id'], drive_id=drive_id).first()
    if already:
        flash('You have already applied for this drive!', 'error')
        return redirect(url_for('student_dashboard'))
    db.session.add(Application(student_id=session['user_id'], drive_id=drive_id))
    db.session.commit()
    flash(f'Successfully applied to {drive.title}!', 'success')
    return redirect(url_for('student_dashboard'))

@app.route('/student/edit_profile', methods=['GET', 'POST'])
@login_required('student')
def edit_student_profile():
    student = Student.query.get(session['user_id'])
    if request.method == 'POST':
        student.name = request.form.get('name', student.name).strip()
        student.phone = request.form.get('phone', student.phone)
        student.branch = request.form.get('branch', student.branch)
        student.year = request.form.get('year', student.year)
        student.skills = request.form.get('skills', student.skills)
        cgpa_raw = request.form.get('cgpa')
        if cgpa_raw:
            try:
                cgpa = float(cgpa_raw)
                if 0 <= cgpa <= 10:
                    student.cgpa = cgpa
            except ValueError:
                pass
        if 'resume' in request.files:
            file = request.files['resume']
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(f"resume_{student.id}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                student.resume_filename = filename
        new_pw = request.form.get('new_password', '')
        if new_pw:
            if len(new_pw) < 6:
                flash('New password must be at least 6 characters.', 'error')
                return redirect(url_for('edit_student_profile'))
            student.password = generate_password_hash(new_pw)
        session['user_name'] = student.name
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('student_dashboard'))
    return render_template('student/edit_profile.html', student=student)

@app.route('/company/dashboard')
@login_required('company')
def company_dashboard():
    company = Company.query.get(session['user_id'])
    drives = Drive.query.filter_by(company_id=company.id).order_by(Drive.created_at.desc()).all()
    total_applicants = sum(len(d.applications) for d in drives)
    return render_template('company/dashboard.html', company=company, drives=drives, total_applicants=total_applicants)

@app.route('/company/create_drive', methods=['GET', 'POST'])
@login_required('company')
def create_drive():
    company = Company.query.get(session['user_id'])
    if not company.is_approved:
        flash('Your account is not approved yet.', 'error')
        return redirect(url_for('company_dashboard'))
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        if not title:
            flash('Drive title is required.', 'error')
            return redirect(url_for('create_drive'))
        d = Drive(title=title, description=request.form.get('description'),
                  role=request.form.get('role'), package=request.form.get('package'),
                  eligibility_cgpa=float(request.form.get('eligibility_cgpa')) if request.form.get('eligibility_cgpa') else None,
                  eligible_branches=request.form.get('eligible_branches'),
                  last_date=request.form.get('last_date'), drive_date=request.form.get('drive_date'),
                  status='Pending', company_id=session['user_id'])
        db.session.add(d)
        db.session.commit()
        flash('Drive submitted for admin approval!', 'success')
        return redirect(url_for('company_dashboard'))
    return render_template('company/create_drive.html')

@app.route('/company/edit_drive/<int:drive_id>', methods=['GET', 'POST'])
@login_required('company')
def edit_drive(drive_id):
    drive = Drive.query.get_or_404(drive_id)
    if drive.company_id != session['user_id']:
        flash('Unauthorized.', 'error')
        return redirect(url_for('company_dashboard'))
    if request.method == 'POST':
        drive.title = request.form.get('title', drive.title)
        drive.description = request.form.get('description')
        drive.role = request.form.get('role')
        drive.package = request.form.get('package')
        drive.eligibility_cgpa = float(request.form.get('eligibility_cgpa')) if request.form.get('eligibility_cgpa') else None
        drive.eligible_branches = request.form.get('eligible_branches')
        drive.last_date = request.form.get('last_date')
        drive.drive_date = request.form.get('drive_date')
        if drive.status == 'Active':
            drive.status = 'Pending'
            flash('Drive updated and resubmitted for admin approval.', 'success')
        else:
            flash('Drive updated successfully!', 'success')
        db.session.commit()
        return redirect(url_for('company_dashboard'))
    return render_template('company/edit_drive.html', drive=drive)

@app.route('/company/delete_drive/<int:drive_id>', methods=['POST'])
@login_required('company')
def delete_drive(drive_id):
    drive = Drive.query.get_or_404(drive_id)
    if drive.company_id != session['user_id']:
        flash('Unauthorized.', 'error')
        return redirect(url_for('company_dashboard'))
    db.session.delete(drive)
    db.session.commit()
    flash('Drive removed successfully.', 'success')
    return redirect(url_for('company_dashboard'))

@app.route('/company/close_drive/<int:drive_id>', methods=['POST'])
@login_required('company')
def close_drive(drive_id):
    drive = Drive.query.get_or_404(drive_id)
    if drive.company_id != session['user_id']:
        flash('Unauthorized.', 'error')
        return redirect(url_for('company_dashboard'))
    drive.status = 'Closed'
    db.session.commit()
    flash('Drive closed.', 'success')
    return redirect(url_for('company_dashboard'))

@app.route('/company/applications/<int:drive_id>')
@login_required('company')
def view_applications(drive_id):
    drive = Drive.query.get_or_404(drive_id)
    if drive.company_id != session['user_id']:
        flash('Unauthorized.', 'error')
        return redirect(url_for('company_dashboard'))
    applications = Application.query.filter_by(drive_id=drive_id).order_by(Application.applied_at.desc()).all()
    return render_template('company/applications.html', drive=drive, applications=applications)

@app.route('/company/update_status/<int:app_id>', methods=['POST'])
@login_required('company')
def update_application_status(app_id):
    application = Application.query.get_or_404(app_id)
    drive = Drive.query.get(application.drive_id)
    if drive.company_id != session['user_id']:
        flash('Unauthorized.', 'error')
        return redirect(url_for('company_dashboard'))
    new_status = request.form.get('status')
    if new_status in ['Applied', 'Shortlisted', 'Selected', 'Rejected']:
        application.status = new_status
        db.session.commit()
        flash(f'Status updated to {new_status}.', 'success')
    return redirect(url_for('view_applications', drive_id=application.drive_id))

@app.route('/company/edit_profile', methods=['GET', 'POST'])
@login_required('company')
def edit_company_profile():
    company = Company.query.get(session['user_id'])
    if request.method == 'POST':
        company.name = request.form.get('name', company.name).strip()
        company.industry = request.form.get('industry', company.industry)
        company.website = request.form.get('website', company.website)
        company.description = request.form.get('description', company.description)
        new_pw = request.form.get('new_password', '')
        if new_pw:
            if len(new_pw) < 6:
                flash('Password must be at least 6 characters.', 'error')
                return redirect(url_for('edit_company_profile'))
            company.password = generate_password_hash(new_pw)
        session['user_name'] = company.name
        db.session.commit()
        flash('Profile updated!', 'success')
        return redirect(url_for('company_dashboard'))
    return render_template('company/edit_profile.html', company=company)

@app.route('/admin/dashboard')
@login_required('admin')
def admin_dashboard():
    students = Student.query.order_by(Student.registered_at.desc()).all()
    companies = Company.query.order_by(Company.registered_at.desc()).all()
    drives = Drive.query.order_by(Drive.created_at.desc()).all()
    applications = Application.query.order_by(Application.applied_at.desc()).all()
    placed_count = Application.query.filter_by(status='Selected').count()
    pending_companies = Company.query.filter_by(is_approved=False, is_active=True).count()
    pending_drives = Drive.query.filter_by(status='Pending').count()
    branch_stats = {}
    for s in students:
        if s.branch:
            branch_stats[s.branch] = branch_stats.get(s.branch, 0) + 1
    status_stats = {
        'Applied': Application.query.filter_by(status='Applied').count(),
        'Shortlisted': Application.query.filter_by(status='Shortlisted').count(),
        'Selected': Application.query.filter_by(status='Selected').count(),
        'Rejected': Application.query.filter_by(status='Rejected').count(),
    }
    return render_template('admin/dashboard.html',
                           students=students, companies=companies,
                           drives=drives, applications=applications,
                           placed_count=placed_count,
                           pending_companies=pending_companies,
                           pending_drives=pending_drives,
                           branch_stats=branch_stats,
                           status_stats=status_stats)

@app.route('/admin/approve_company/<int:company_id>', methods=['POST'])
@login_required('admin')
def approve_company(company_id):
    company = Company.query.get_or_404(company_id)
    company.is_approved = True
    db.session.commit()
    flash(f'{company.name} approved!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/reject_company/<int:company_id>', methods=['POST'])
@login_required('admin')
def reject_company(company_id):
    company = Company.query.get_or_404(company_id)
    company.is_active = False
    db.session.commit()
    flash(f'{company.name} rejected.', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/toggle_student/<int:student_id>', methods=['POST'])
@login_required('admin')
def toggle_student(student_id):
    student = Student.query.get_or_404(student_id)
    student.is_active = not student.is_active
    db.session.commit()
    status = 'activated' if student.is_active else 'blacklisted'
    flash(f'{student.name} {status}.', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/toggle_company/<int:company_id>', methods=['POST'])
@login_required('admin')
def toggle_company(company_id):
    company = Company.query.get_or_404(company_id)
    company.is_active = not company.is_active
    db.session.commit()
    status = 'activated' if company.is_active else 'blacklisted'
    flash(f'{company.name} {status}.', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/approve_drive/<int:drive_id>', methods=['POST'])
@login_required('admin')
def approve_drive(drive_id):
    drive = Drive.query.get_or_404(drive_id)
    drive.status = 'Active'
    db.session.commit()
    flash(f'Drive "{drive.title}" approved!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/reject_drive/<int:drive_id>', methods=['POST'])
@login_required('admin')
def reject_drive(drive_id):
    drive = Drive.query.get_or_404(drive_id)
    drive.status = 'Rejected'
    db.session.commit()
    flash(f'Drive "{drive.title}" rejected.', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/search')
@login_required('admin')
def admin_search():
    query = request.args.get('q', '')
    branch = request.args.get('branch', '')
    min_cgpa = request.args.get('min_cgpa', '')
    search_type = request.args.get('type', 'students')
    students = []
    companies = []
    if search_type in ('students', 'all'):
        sq = Student.query
        if query:
            sq = sq.filter(Student.name.ilike(f'%{query}%') | Student.email.ilike(f'%{query}%') | Student.phone.ilike(f'%{query}%'))
        if branch:
            sq = sq.filter(Student.branch == branch)
        if min_cgpa:
            try:
                sq = sq.filter(Student.cgpa >= float(min_cgpa))
            except ValueError:
                pass
        students = sq.all()
    if search_type in ('companies', 'all'):
        cq = Company.query
        if query:
            cq = cq.filter(Company.name.ilike(f'%{query}%') | Company.email.ilike(f'%{query}%'))
        companies = cq.all()
    return render_template('admin/search_results.html',
                           students=students, companies=companies,
                           query=query, branch=branch, min_cgpa=min_cgpa, search_type=search_type)

@app.route('/api/students')
def api_students():
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 401
    students = Student.query.all()
    return jsonify([{'id': s.id, 'name': s.name, 'email': s.email, 'branch': s.branch,
                     'cgpa': s.cgpa, 'year': s.year, 'phone': s.phone, 'skills': s.skills,
                     'is_active': s.is_active, 'applications': len(s.applications)} for s in students])

@app.route('/api/companies')
def api_companies():
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 401
    companies = Company.query.all()
    return jsonify([{'id': c.id, 'name': c.name, 'email': c.email, 'industry': c.industry,
                     'website': c.website, 'is_approved': c.is_approved, 'is_active': c.is_active,
                     'drives': len(c.drives)} for c in companies])

@app.route('/api/drives')
def api_drives():
    drives = Drive.query.filter_by(status='Active').all()
    return jsonify([{'id': d.id, 'title': d.title, 'company': d.company.name, 'role': d.role,
                     'package': d.package, 'eligibility_cgpa': d.eligibility_cgpa,
                     'eligible_branches': d.eligible_branches, 'last_date': d.last_date,
                     'drive_date': d.drive_date, 'applicants': len(d.applications)} for d in drives])

@app.route('/api/applications')
def api_applications():
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 401
    apps = Application.query.all()
    return jsonify([{'id': a.id, 'student': a.student.name, 'drive': a.drive.title,
                     'company': a.drive.company.name, 'status': a.status,
                     'applied_at': a.applied_at.isoformat()} for a in apps])

@app.route('/api/stats')
def api_stats():
    return jsonify({
        'total_students': Student.query.filter_by(is_active=True).count(),
        'total_companies': Company.query.filter_by(is_approved=True, is_active=True).count(),
        'active_drives': Drive.query.filter_by(status='Active').count(),
        'total_placed': Application.query.filter_by(status='Selected').count(),
        'total_applications': Application.query.count()
    })

def init_db():
    with app.app_context():
        db.create_all()
        if not Admin.query.first():
            db.session.add(Admin(email='admin@placement.com',
                                 password=generate_password_hash('admin123'), name='Super Admin'))
            db.session.commit()

if __name__ == '__main__':
    init_db()
    app.run(debug=True)