# Blood Bank Management System

A comprehensive, secure, and professional web-based Blood Bank Management System with role-based access control, donor management, inventory tracking, demand prediction, and automated blood request processing.

## 🩸 Features

### 1. Security & Authentication
- **User Registration & Login**: Secure authentication with encrypted password storage
- **Role-Based Access Control (RBAC)**: Three user roles - Admin, Donor, and Hospital
- **Session Management**: Secure session handling with automatic logout
- **Password Encryption**: Werkzeug password hashing for data security

### 2. Donor Management
- Online donor registration with complete profile
- Donation history tracking
- Eligibility status management
- Campaign registration and participation
- Personal dashboard for donors

### 3. Blood Inventory Management
- Complete blood unit tracking with unique Bag IDs
- Blood group categorization (A+, A-, B+, B-, O+, O-, AB+, AB-)
- Collection and expiry date tracking
- Real-time stock availability
- Status tracking (Available, Issued, Expired)

### 4. Blood Request System
- Online blood request submission by hospitals
- Instant notification to admin
- **20-minute response time** guarantee
- Automated stock checking
- Request approval/rejection workflow
- Blood unit allocation and tracking

### 5. Donation Campaigns
- Campaign creation and management
- Online donor registration for campaigns
- Location, date, and time scheduling
- Participant tracking
- Campaign status management

### 6. Demand Prediction (AI-Powered)
- Historical data analysis (last 3 months)
- Blood group demand forecasting
- Shortage incident tracking
- Predictive recommendations for campaigns
- Four-level prediction system (Very High, High, Medium, Low)

### 7. Comprehensive Reports
- **Stock Report**: Available, issued, expired, and expiring units
- **Donor Report**: Donor statistics by blood group and eligibility
- **Request Report**: Complete request history with status
- **Demand Prediction Report**: Future demand forecasting
- Visual charts and graphs for all reports

## 🚀 Technology Stack

- **Backend**: Python Flask 3.0
- **Database**: SQLite (SQLAlchemy ORM)
- **Authentication**: Flask-Login with Werkzeug password hashing
- **Frontend**: Bootstrap 5.3, HTML5, CSS3
- **Charts**: Chart.js 4.4
- **Icons**: Bootstrap Icons

## 📋 Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Setup Instructions

1. **Clone or navigate to the project directory**
```bash
cd /Users/akil/Desktop/bloodbank
```

2. **Install required dependencies**
```bash
pip install -r requirements.txt
```

3. **Initialize the database**
```bash
python app.py
```
The database will be automatically created on first run.

Alternatively, use Flask CLI:
```bash
flask --app app init-db
```

4. **Run the application**
```bash
python app.py
```

The application will be available at: `http://localhost:5000`

## 👤 Default Admin Credentials

- **Username**: `admin`
- **Password**: `admin123`

⚠️ **Important**: Change the default admin password after first login in production!

## 📂 Project Structure

```
bloodbank/
├── app.py                      # Main application file
├── models.py                   # Database models
├── config.py                   # Configuration settings
├── requirements.txt            # Python dependencies
├── README.md                   # Project documentation
├── bloodbank.db               # SQLite database (created on first run)
├── templates/                 # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── admin/                 # Admin templates
│   │   ├── dashboard.html
│   │   ├── donors.html
│   │   ├── blood_units.html
│   │   ├── add_blood_unit.html
│   │   ├── requests.html
│   │   ├── process_request.html
│   │   ├── camps.html
│   │   ├── add_camp.html
│   │   ├── reports.html
│   │   ├── stock_report.html
│   │   ├── donor_report.html
│   │   ├── request_report.html
│   │   └── demand_prediction.html
│   ├── donor/                 # Donor templates
│   │   ├── dashboard.html
│   │   ├── profile.html
│   │   └── campaigns.html
│   └── hospital/              # Hospital templates
│       ├── dashboard.html
│       ├── request_blood.html
│       └── requests.html
└── static/                    # Static files
    ├── css/
    │   └── style.css
    └── js/
```

## 🗄️ Database Schema

### Tables
1. **users** - Authentication and role management
2. **donors** - Donor profile information
3. **hospitals** - Hospital/patient information
4. **blood_units** - Blood inventory management
5. **blood_requests** - Blood request tracking
6. **request_allocations** - Blood unit allocation mapping
7. **camps** - Donation campaign information
8. **appointments** - Donor campaign registrations
9. **audit_logs** - System activity logging

## 🔐 Security Features

1. **Password Security**: All passwords are hashed using Werkzeug's secure password hashing
2. **Session Security**: HTTP-only cookies with secure session management
3. **Role-Based Access**: Strict access control based on user roles
4. **SQL Injection Prevention**: SQLAlchemy ORM prevents SQL injection
5. **Audit Logging**: All critical operations are logged with timestamps

## 📊 User Roles & Permissions

### Admin
- Full system access
- Manage donors and blood inventory
- Process blood requests (approve/reject)
- Create and manage campaigns
- View all reports and predictions
- Access audit logs

### Donor
- View personal profile
- View donation history
- Register for campaigns
- View upcoming campaigns
- Track campaign registrations

### Hospital
- Submit blood requests
- View request status and history
- View admin responses
- Track approved and fulfilled requests

## 🔄 Blood Request Workflow

1. Hospital submits blood request online
2. System sends instant notification to admin
3. Admin reviews request and checks stock within 20 minutes
4. Admin approves or rejects with reason
5. If approved, blood units are automatically allocated
6. Hospital receives confirmation with Request ID
7. Patient visits blood bank with Request ID to collect blood
8. Admin marks request as fulfilled after blood issuance

## 📈 Demand Prediction Logic

The system analyzes the last 3 months of data:
- **Very High**: 3+ shortage incidents (out of stock)
- **High**: More than 30 requests
- **Medium**: 15-30 requests
- **Low**: Less than 15 requests

Recommendations are provided based on prediction levels.

## 🎨 UI Features

- Modern and professional Bootstrap 5 design
- Responsive layout for all devices
- Interactive charts using Chart.js
- Color-coded status badges
- Modal dialogs for detailed information
- Real-time dashboard updates

## 🛠️ Configuration

Edit `config.py` to customize:
- Secret key for sessions
- Database URI
- Session timeout
- Admin response time settings

## 📝 Usage Examples

### Register as a Donor
1. Navigate to Register page
2. Select "Donor" role
3. Fill in personal and medical information
4. Submit and login

### Request Blood (Hospital)
1. Login as hospital user
2. Click "Request Blood"
3. Fill patient and blood requirement details
4. Submit request
5. Wait for admin response (within 20 minutes)

### Process Request (Admin)
1. Login as admin
2. View pending requests on dashboard
3. Click "Process" on a request
4. Review patient details and stock availability
5. Approve or reject with admin notes
6. Blood units automatically allocated if approved

## 🔧 Troubleshooting

### Database Issues
```bash
# Delete existing database and reinitialize
rm bloodbank.db
python app.py
```

### Port Already in Use
Change port in `app.py`:
```python
app.run(debug=True, port=5001)  # Change to any available port
```

## 📞 Support

For issues, questions, or contributions, please refer to the project documentation or contact the development team.

## 📄 License

This project is developed for educational and professional use.

## 🎯 Future Enhancements

- SMS/Email notifications
- Mobile application
- Blood donation appointment scheduling
- Donor rewards and gamification
- Integration with hospital management systems
- Advanced analytics and ML predictions
- Multi-language support
- PDF report generation

---

**Developed with ❤️ for saving lives through efficient blood bank management**

