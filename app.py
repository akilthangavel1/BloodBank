from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from functools import wraps
from datetime import datetime, timedelta, date
from models import db, User, Donor, Hospital, BloodUnit, BloodRequest, RequestAllocation, Camp, Appointment, AuditLog
from config import Config
import secrets

app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# Add context processor to make date/timedelta available in templates
@app.context_processor
def inject_datetime():
    return {
        'datetime': datetime,
        'timedelta': timedelta,
        'date': date,
        'today': date.today()
    }


# Role-based access control decorator
def role_required(*roles):
    """Decorator to restrict access to specific user roles"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Please log in to access this page.', 'warning')
                return redirect(url_for('login'))
            if current_user.role not in roles:
                flash('You do not have permission to access this page.', 'danger')
                return redirect(url_for('dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def log_activity(action, description):
    """Log important admin activities"""
    try:
        log = AuditLog(
            user_id=current_user.id if current_user.is_authenticated else None,
            action=action,
            description=description,
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
    except:
        pass


# ==================== AUTHENTICATION ROUTES ====================

@app.route('/')
def index():
    """Home page"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('index.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login with authentication"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            if not user.is_active:
                flash('Your account has been deactivated. Please contact admin.', 'danger')
                return redirect(url_for('login'))
            
            login_user(user, remember=True)
            log_activity('LOGIN', f'User {username} logged in successfully')
            
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'danger')
            log_activity('FAILED_LOGIN', f'Failed login attempt for username: {username}')
    
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration page (Hospital only - Donors registered by staff)"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        role = request.form.get('role')
        
        # Block donor registration - only staff can register donors
        if role == 'donor':
            flash('Donor registration must be done at the blood bank by staff. Please visit in person.', 'warning')
            return redirect(url_for('register'))
        
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        # Check if username or email already exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'danger')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'danger')
            return redirect(url_for('register'))
        
        # Create user (hospital only)
        user = User(username=username, email=email, role=role)
        user.set_password(password)
        db.session.add(user)
        db.session.flush()
        
        # Create hospital profile
        if role == 'hospital':
            hospital = Hospital(
                user_id=user.id,
                hospital_name=request.form.get('hospital_name'),
                contact_person=request.form.get('contact_person'),
                phone=request.form.get('phone'),
                address=request.form.get('address'),
                license_number=request.form.get('license_number', '')
            )
            db.session.add(hospital)
        
        db.session.commit()
        log_activity('REGISTRATION', f'New {role} registered: {username}')
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')


@app.route('/logout')
@login_required
def logout():
    """User logout"""
    log_activity('LOGOUT', f'User {current_user.username} logged out')
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('index'))


@app.route('/dashboard')
@login_required
def dashboard():
    """Role-based dashboard"""
    if current_user.role == 'admin':
        return redirect(url_for('admin_dashboard'))
    elif current_user.role == 'donor':
        return redirect(url_for('donor_dashboard'))
    elif current_user.role == 'hospital':
        return redirect(url_for('hospital_dashboard'))
    else:
        flash('Invalid role', 'danger')
        return redirect(url_for('logout'))


# ==================== ADMIN ROUTES ====================

@app.route('/admin/dashboard')
@login_required
@role_required('admin')
def admin_dashboard():
    """Admin main dashboard"""
    # Statistics
    total_donors = Donor.query.count()
    total_blood_units = BloodUnit.query.count()
    available_units = BloodUnit.query.filter_by(status='available').count()
    pending_requests = BloodRequest.query.filter_by(status='pending').count()
    
    # Recent requests (last 24 hours)
    yesterday = datetime.utcnow() - timedelta(days=1)
    recent_requests = BloodRequest.query.filter(BloodRequest.created_at >= yesterday).order_by(BloodRequest.created_at.desc()).limit(10).all()
    
    # Blood group wise stock
    blood_groups = ['A+', 'A-', 'B+', 'B-', 'O+', 'O-', 'AB+', 'AB-']
    stock_data = {}
    for bg in blood_groups:
        stock_data[bg] = BloodUnit.query.filter_by(blood_group=bg, status='available').count()
    
    return render_template('admin/dashboard.html',
                         total_donors=total_donors,
                         total_blood_units=total_blood_units,
                         available_units=available_units,
                         pending_requests=pending_requests,
                         recent_requests=recent_requests,
                         stock_data=stock_data)


@app.route('/admin/donors')
@login_required
@role_required('admin')
def admin_donors():
    """Manage donors"""
    donors = Donor.query.order_by(Donor.created_at.desc()).all()
    return render_template('admin/donors.html', donors=donors)


@app.route('/admin/donors/add', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def add_donor():
    """Add new donor (staff only)"""
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        # Validate passwords match
        if password != confirm_password:
            flash('Passwords do not match', 'danger')
            return redirect(url_for('add_donor'))
        
        # Check if username or email already exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'danger')
            return redirect(url_for('add_donor'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'danger')
            return redirect(url_for('add_donor'))
        
        # Create user account
        user = User(username=username, email=email, role='donor')
        user.set_password(password)
        db.session.add(user)
        db.session.flush()
        
        # Create donor profile
        last_donation_date = request.form.get('last_donation_date')
        donor = Donor(
            user_id=user.id,
            full_name=request.form.get('full_name'),
            age=int(request.form.get('age')),
            gender=request.form.get('gender'),
            blood_group=request.form.get('blood_group'),
            phone=request.form.get('phone'),
            address=request.form.get('address'),
            medical_conditions=request.form.get('medical_conditions', ''),
            is_eligible=bool(int(request.form.get('is_eligible', 1))),
            last_donation_date=datetime.strptime(last_donation_date, '%Y-%m-%d').date() if last_donation_date else None
        )
        db.session.add(donor)
        db.session.commit()
        
        log_activity('ADD_DONOR', f'Added new donor: {donor.full_name} ({donor.blood_group})')
        
        flash(f'Donor {donor.full_name} registered successfully! Login: {username}', 'success')
        return redirect(url_for('admin_donors'))
    
    return render_template('admin/add_donor.html')


@app.route('/admin/blood-units')
@login_required
@role_required('admin')
def admin_blood_units():
    """Manage blood inventory"""
    units = BloodUnit.query.order_by(BloodUnit.collection_date.desc()).all()
    return render_template('admin/blood_units.html', units=units)


@app.route('/admin/blood-units/add', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def add_blood_unit():
    """Add new blood unit to inventory"""
    if request.method == 'POST':
        bag_id = request.form.get('bag_id')
        donor_id = int(request.form.get('donor_id'))
        blood_group = request.form.get('blood_group')
        volume_ml = int(request.form.get('volume_ml', 450))
        collection_date = datetime.strptime(request.form.get('collection_date'), '%Y-%m-%d').date()
        expiry_date = datetime.strptime(request.form.get('expiry_date'), '%Y-%m-%d').date()
        
        # Check if bag_id already exists
        if BloodUnit.query.filter_by(bag_id=bag_id).first():
            flash('Bag ID already exists', 'danger')
            return redirect(url_for('add_blood_unit'))
        
        unit = BloodUnit(
            bag_id=bag_id,
            donor_id=donor_id,
            blood_group=blood_group,
            volume_ml=volume_ml,
            collection_date=collection_date,
            expiry_date=expiry_date,
            status='available'
        )
        
        db.session.add(unit)
        db.session.commit()
        
        log_activity('ADD_BLOOD_UNIT', f'Added blood unit {bag_id} ({blood_group})')
        flash('Blood unit added successfully', 'success')
        return redirect(url_for('admin_blood_units'))
    
    donors = Donor.query.filter_by(is_eligible=True).all()
    return render_template('admin/add_blood_unit.html', donors=donors)


@app.route('/admin/requests')
@login_required
@role_required('admin')
def admin_requests():
    """Manage blood requests"""
    status_filter = request.args.get('status', 'all')
    
    if status_filter == 'all':
        requests = BloodRequest.query.order_by(BloodRequest.created_at.desc()).all()
    else:
        requests = BloodRequest.query.filter_by(status=status_filter).order_by(BloodRequest.created_at.desc()).all()
    
    return render_template('admin/requests.html', requests=requests, status_filter=status_filter)


@app.route('/admin/requests/<int:request_id>/process', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def process_request(request_id):
    """Process blood request - approve or reject"""
    blood_request = BloodRequest.query.get_or_404(request_id)
    
    if request.method == 'POST':
        action = request.form.get('action')
        admin_response = request.form.get('admin_response')
        
        if action == 'approve':
            units_needed = blood_request.units_needed
            
            # Find available blood units
            available_units = BloodUnit.query.filter_by(
                blood_group=blood_request.blood_group,
                status='available'
            ).filter(BloodUnit.expiry_date > date.today()).limit(units_needed).all()
            
            if len(available_units) < units_needed:
                flash(f'Not enough blood units available. Only {len(available_units)} units found.', 'danger')
                return redirect(url_for('process_request', request_id=request_id))
            
            # Allocate blood units
            for unit in available_units:
                allocation = RequestAllocation(
                    request_id=blood_request.id,
                    blood_unit_id=unit.id
                )
                unit.status = 'issued'
                unit.issued_at = datetime.utcnow()
                db.session.add(allocation)
            
            blood_request.status = 'approved'
            blood_request.admin_response = admin_response
            blood_request.responded_at = datetime.utcnow()
            
            log_activity('APPROVE_REQUEST', f'Approved blood request {blood_request.request_id}')
            flash('Request approved and blood units allocated', 'success')
        
        elif action == 'reject':
            blood_request.status = 'rejected'
            blood_request.admin_response = admin_response
            blood_request.responded_at = datetime.utcnow()
            
            log_activity('REJECT_REQUEST', f'Rejected blood request {blood_request.request_id}')
            flash('Request rejected', 'info')
        
        db.session.commit()
        return redirect(url_for('admin_requests'))
    
    # Check available stock
    available_stock = BloodUnit.query.filter_by(
        blood_group=blood_request.blood_group,
        status='available'
    ).filter(BloodUnit.expiry_date > date.today()).count()
    
    return render_template('admin/process_request.html', 
                         blood_request=blood_request,
                         available_stock=available_stock)


@app.route('/admin/camps')
@login_required
@role_required('admin')
def admin_camps():
    """Manage donation campaigns"""
    camps = Camp.query.order_by(Camp.camp_date.desc()).all()
    return render_template('admin/camps.html', camps=camps)


@app.route('/admin/camps/add', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def add_camp():
    """Add new donation campaign"""
    if request.method == 'POST':
        camp = Camp(
            camp_name=request.form.get('camp_name'),
            location=request.form.get('location'),
            camp_date=datetime.strptime(request.form.get('camp_date'), '%Y-%m-%d').date(),
            start_time=datetime.strptime(request.form.get('start_time'), '%H:%M').time(),
            end_time=datetime.strptime(request.form.get('end_time'), '%H:%M').time(),
            description=request.form.get('description', ''),
            status='upcoming'
        )
        
        db.session.add(camp)
        db.session.commit()
        
        log_activity('CREATE_CAMP', f'Created donation campaign: {camp.camp_name}')
        flash('Campaign created successfully', 'success')
        return redirect(url_for('admin_camps'))
    
    return render_template('admin/add_camp.html')


@app.route('/admin/reports')
@login_required
@role_required('admin')
def admin_reports():
    """Reports dashboard"""
    return render_template('admin/reports.html')


@app.route('/admin/reports/stock')
@login_required
@role_required('admin')
def stock_report():
    """Stock report - available units per blood group"""
    blood_groups = ['A+', 'A-', 'B+', 'B-', 'O+', 'O-', 'AB+', 'AB-']
    
    report_data = []
    for bg in blood_groups:
        available = BloodUnit.query.filter_by(blood_group=bg, status='available').count()
        issued = BloodUnit.query.filter_by(blood_group=bg, status='issued').count()
        expired = BloodUnit.query.filter_by(blood_group=bg, status='expired').count()
        
        # Expiring soon (within 7 days)
        expiring_date = date.today() + timedelta(days=7)
        expiring_soon = BloodUnit.query.filter_by(blood_group=bg, status='available').filter(
            BloodUnit.expiry_date <= expiring_date,
            BloodUnit.expiry_date > date.today()
        ).count()
        
        report_data.append({
            'blood_group': bg,
            'available': available,
            'issued': issued,
            'expired': expired,
            'expiring_soon': expiring_soon,
            'total': available + issued + expired
        })
    
    return render_template('admin/stock_report.html', report_data=report_data)


@app.route('/admin/reports/donors')
@login_required
@role_required('admin')
def donor_report():
    """Donor report"""
    blood_groups = ['A+', 'A-', 'B+', 'B-', 'O+', 'O-', 'AB+', 'AB-']
    
    report_data = []
    for bg in blood_groups:
        total = Donor.query.filter_by(blood_group=bg).count()
        eligible = Donor.query.filter_by(blood_group=bg, is_eligible=True).count()
        
        report_data.append({
            'blood_group': bg,
            'total': total,
            'eligible': eligible,
            'ineligible': total - eligible
        })
    
    all_donors = Donor.query.order_by(Donor.created_at.desc()).all()
    
    return render_template('admin/donor_report.html', 
                         report_data=report_data,
                         all_donors=all_donors)


@app.route('/admin/reports/requests')
@login_required
@role_required('admin')
def request_report():
    """Request report"""
    all_requests = BloodRequest.query.order_by(BloodRequest.created_at.desc()).all()
    
    # Status summary
    pending = BloodRequest.query.filter_by(status='pending').count()
    approved = BloodRequest.query.filter_by(status='approved').count()
    rejected = BloodRequest.query.filter_by(status='rejected').count()
    fulfilled = BloodRequest.query.filter_by(status='fulfilled').count()
    
    return render_template('admin/request_report.html',
                         all_requests=all_requests,
                         pending=pending,
                         approved=approved,
                         rejected=rejected,
                         fulfilled=fulfilled)


@app.route('/admin/reports/demand-prediction')
@login_required
@role_required('admin')
def demand_prediction():
    """Demand prediction report based on historical data"""
    blood_groups = ['A+', 'A-', 'B+', 'B-', 'O+', 'O-', 'AB+', 'AB-']
    
    # Analyze last 3 months
    three_months_ago = datetime.utcnow() - timedelta(days=90)
    
    prediction_data = []
    for bg in blood_groups:
        # Total requests in last 3 months
        requests = BloodRequest.query.filter(
            BloodRequest.blood_group == bg,
            BloodRequest.created_at >= three_months_ago
        ).count()
        
        # Total units requested
        total_units = db.session.query(db.func.sum(BloodRequest.units_needed)).filter(
            BloodRequest.blood_group == bg,
            BloodRequest.created_at >= three_months_ago
        ).scalar() or 0
        
        # Shortage incidents (rejected due to unavailability)
        shortages = BloodRequest.query.filter(
            BloodRequest.blood_group == bg,
            BloodRequest.status == 'rejected',
            BloodRequest.created_at >= three_months_ago
        ).count()
        
        # Prediction logic
        if shortages >= 3:
            prediction = 'Very High'
        elif requests > 30:
            prediction = 'High'
        elif requests >= 15:
            prediction = 'Medium'
        else:
            prediction = 'Low'
        
        prediction_data.append({
            'blood_group': bg,
            'requests': requests,
            'units_requested': total_units,
            'shortages': shortages,
            'prediction': prediction
        })
    
    return render_template('admin/demand_prediction.html', prediction_data=prediction_data)


# ==================== DONOR ROUTES ====================

@app.route('/donor/dashboard')
@login_required
@role_required('donor')
def donor_dashboard():
    """Donor dashboard"""
    donor = Donor.query.filter_by(user_id=current_user.id).first()
    
    # Donation history
    donations = BloodUnit.query.filter_by(donor_id=donor.id).order_by(BloodUnit.collection_date.desc()).all()
    
    # Upcoming campaigns
    upcoming_camps = Camp.query.filter(Camp.camp_date >= date.today()).order_by(Camp.camp_date).limit(5).all()
    
    # My appointments
    my_appointments = Appointment.query.filter_by(donor_id=donor.id).order_by(Appointment.registered_at.desc()).all()
    
    return render_template('donor/dashboard.html',
                         donor=donor,
                         donations=donations,
                         upcoming_camps=upcoming_camps,
                         my_appointments=my_appointments)


@app.route('/donor/profile')
@login_required
@role_required('donor')
def donor_profile():
    """Donor profile page"""
    donor = Donor.query.filter_by(user_id=current_user.id).first()
    return render_template('donor/profile.html', donor=donor)


@app.route('/donor/campaigns')
@login_required
@role_required('donor')
def donor_campaigns():
    """View upcoming donation campaigns"""
    upcoming_camps = Camp.query.filter(Camp.camp_date >= date.today()).order_by(Camp.camp_date).all()
    donor = Donor.query.filter_by(user_id=current_user.id).first()
    
    # Get camps donor has already registered for
    registered_camp_ids = [apt.camp_id for apt in Appointment.query.filter_by(donor_id=donor.id).all()]
    
    return render_template('donor/campaigns.html',
                         upcoming_camps=upcoming_camps,
                         registered_camp_ids=registered_camp_ids)


@app.route('/donor/campaigns/<int:camp_id>/register', methods=['POST'])
@login_required
@role_required('donor')
def register_for_camp(camp_id):
    """Register for a donation campaign"""
    donor = Donor.query.filter_by(user_id=current_user.id).first()
    camp = Camp.query.get_or_404(camp_id)
    
    # Check if already registered
    existing = Appointment.query.filter_by(donor_id=donor.id, camp_id=camp_id).first()
    if existing:
        flash('You are already registered for this campaign', 'info')
        return redirect(url_for('donor_campaigns'))
    
    appointment = Appointment(
        donor_id=donor.id,
        camp_id=camp_id,
        status='registered'
    )
    
    db.session.add(appointment)
    db.session.commit()
    
    flash('Successfully registered for the campaign', 'success')
    return redirect(url_for('donor_campaigns'))


# ==================== HOSPITAL ROUTES ====================

@app.route('/hospital/dashboard')
@login_required
@role_required('hospital')
def hospital_dashboard():
    """Hospital dashboard"""
    hospital = Hospital.query.filter_by(user_id=current_user.id).first()
    
    # My requests
    my_requests = BloodRequest.query.filter_by(hospital_id=hospital.id).order_by(BloodRequest.created_at.desc()).all()
    
    # Statistics
    total_requests = len(my_requests)
    pending_requests = sum(1 for r in my_requests if r.status == 'pending')
    approved_requests = sum(1 for r in my_requests if r.status == 'approved')
    
    return render_template('hospital/dashboard.html',
                         hospital=hospital,
                         my_requests=my_requests,
                         total_requests=total_requests,
                         pending_requests=pending_requests,
                         approved_requests=approved_requests)


@app.route('/hospital/request-blood', methods=['GET', 'POST'])
@login_required
@role_required('hospital')
def request_blood():
    """Submit blood request"""
    if request.method == 'POST':
        hospital = Hospital.query.filter_by(user_id=current_user.id).first()
        
        # Generate unique request ID
        request_id = f"REQ{datetime.utcnow().strftime('%Y%m%d%H%M%S')}{secrets.token_hex(2).upper()}"
        
        blood_request = BloodRequest(
            request_id=request_id,
            hospital_id=hospital.id,
            patient_name=request.form.get('patient_name'),
            patient_age=int(request.form.get('patient_age')),
            patient_phone=request.form.get('patient_phone'),
            blood_group=request.form.get('blood_group'),
            units_needed=int(request.form.get('units_needed')),
            priority=request.form.get('priority', 'normal'),
            remarks=request.form.get('remarks', ''),
            status='pending'
        )
        
        db.session.add(blood_request)
        db.session.commit()
        
        log_activity('BLOOD_REQUEST', f'New blood request {request_id} for {blood_request.blood_group}')
        flash('Blood request submitted successfully. Admin will respond within 20 minutes.', 'success')
        return redirect(url_for('hospital_dashboard'))
    
    return render_template('hospital/request_blood.html')


@app.route('/hospital/requests')
@login_required
@role_required('hospital')
def hospital_requests():
    """View all my requests"""
    hospital = Hospital.query.filter_by(user_id=current_user.id).first()
    my_requests = BloodRequest.query.filter_by(hospital_id=hospital.id).order_by(BloodRequest.created_at.desc()).all()
    
    return render_template('hospital/requests.html', my_requests=my_requests)


# ==================== DATABASE INITIALIZATION ====================

@app.cli.command()
def init_db():
    """Initialize the database"""
    db.create_all()
    print("Database initialized!")
    
    # Create default admin user
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@bloodbank.com',
            role='admin'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("Default admin user created (username: admin, password: admin123)")


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)

