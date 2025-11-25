from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """User authentication table with role-based access control"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'admin', 'donor', 'hospital'
    email = db.Column(db.String(120), unique=True, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    donor = db.relationship('Donor', backref='user', uselist=False, cascade='all, delete-orphan')
    hospital = db.relationship('Hospital', backref='user', uselist=False, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and store password securely"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password against stored hash"""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username} ({self.role})>'


class Donor(db.Model):
    """Donor profile information"""
    __tablename__ = 'donors'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    blood_group = db.Column(db.String(5), nullable=False)  # A+, A-, B+, B-, O+, O-, AB+, AB-
    phone = db.Column(db.String(15), nullable=False)
    address = db.Column(db.Text, nullable=False)
    medical_conditions = db.Column(db.Text)
    last_donation_date = db.Column(db.Date)
    is_eligible = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    blood_units = db.relationship('BloodUnit', backref='donor', lazy='dynamic')
    appointments = db.relationship('Appointment', backref='donor', lazy='dynamic')
    
    def __repr__(self):
        return f'<Donor {self.full_name} ({self.blood_group})>'


class Hospital(db.Model):
    """Hospital/Patient information"""
    __tablename__ = 'hospitals'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    hospital_name = db.Column(db.String(150), nullable=False)
    contact_person = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    address = db.Column(db.Text, nullable=False)
    license_number = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    blood_requests = db.relationship('BloodRequest', backref='hospital', lazy='dynamic')
    
    def __repr__(self):
        return f'<Hospital {self.hospital_name}>'


class BloodUnit(db.Model):
    """Blood inventory - each collected blood bag"""
    __tablename__ = 'blood_units'
    
    id = db.Column(db.Integer, primary_key=True)
    bag_id = db.Column(db.String(50), unique=True, nullable=False)
    donor_id = db.Column(db.Integer, db.ForeignKey('donors.id'), nullable=False)
    blood_group = db.Column(db.String(5), nullable=False)
    volume_ml = db.Column(db.Integer, default=450)  # Standard blood bag volume
    collection_date = db.Column(db.Date, nullable=False)
    expiry_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='available')  # 'available', 'issued', 'expired'
    camp_id = db.Column(db.Integer, db.ForeignKey('camps.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    issued_at = db.Column(db.DateTime)
    
    # Relationships
    allocations = db.relationship('RequestAllocation', backref='blood_unit', lazy='dynamic')
    
    def __repr__(self):
        return f'<BloodUnit {self.bag_id} ({self.blood_group}) - {self.status}>'


class BloodRequest(db.Model):
    """Patient/Hospital blood requests"""
    __tablename__ = 'blood_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.String(50), unique=True, nullable=False)
    hospital_id = db.Column(db.Integer, db.ForeignKey('hospitals.id'), nullable=False)
    patient_name = db.Column(db.String(100), nullable=False)
    patient_age = db.Column(db.Integer, nullable=False)
    patient_phone = db.Column(db.String(15), nullable=False)
    blood_group = db.Column(db.String(5), nullable=False)
    units_needed = db.Column(db.Integer, nullable=False)
    priority = db.Column(db.String(20), default='normal')  # 'emergency', 'normal'
    status = db.Column(db.String(20), default='pending')  # 'pending', 'approved', 'rejected', 'fulfilled'
    remarks = db.Column(db.Text)
    admin_response = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    responded_at = db.Column(db.DateTime)
    fulfilled_at = db.Column(db.DateTime)
    
    # Relationships
    allocations = db.relationship('RequestAllocation', backref='request', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<BloodRequest {self.request_id} ({self.blood_group}) - {self.status}>'


class RequestAllocation(db.Model):
    """Mapping of blood bags to requests"""
    __tablename__ = 'request_allocations'
    
    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.Integer, db.ForeignKey('blood_requests.id'), nullable=False)
    blood_unit_id = db.Column(db.Integer, db.ForeignKey('blood_units.id'), nullable=False)
    allocated_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<RequestAllocation Request:{self.request_id} Unit:{self.blood_unit_id}>'


class Camp(db.Model):
    """Donation campaigns"""
    __tablename__ = 'camps'
    
    id = db.Column(db.Integer, primary_key=True)
    camp_name = db.Column(db.String(150), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    camp_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default='upcoming')  # 'upcoming', 'ongoing', 'completed'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    appointments = db.relationship('Appointment', backref='camp', lazy='dynamic')
    blood_units = db.relationship('BloodUnit', backref='camp', lazy='dynamic')
    
    def __repr__(self):
        return f'<Camp {self.camp_name} on {self.camp_date}>'


class Appointment(db.Model):
    """Donor registrations for campaigns"""
    __tablename__ = 'appointments'
    
    id = db.Column(db.Integer, primary_key=True)
    donor_id = db.Column(db.Integer, db.ForeignKey('donors.id'), nullable=False)
    camp_id = db.Column(db.Integer, db.ForeignKey('camps.id'), nullable=False)
    status = db.Column(db.String(20), default='registered')  # 'registered', 'attended', 'cancelled', 'donated'
    registered_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Appointment Donor:{self.donor_id} Camp:{self.camp_id}>'


class AuditLog(db.Model):
    """Admin activity and important operations log"""
    __tablename__ = 'audit_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    action = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    ip_address = db.Column(db.String(50))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship
    user = db.relationship('User', backref='audit_logs')
    
    def __repr__(self):
        return f'<AuditLog {self.action} at {self.timestamp}>'

