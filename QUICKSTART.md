# Quick Start Guide - Blood Bank Management System

## ✅ Your Application is Ready!

The Blood Bank Management System has been successfully set up and is **currently running** on your system.

## 🌐 Access the Application

Open your web browser and navigate to:
```
http://localhost:5000
```

or

```
http://127.0.0.1:5000
```

## 🔑 Default Admin Login

To access the admin panel:
- **URL**: http://localhost:5000/login
- **Username**: `admin`
- **Password**: `admin123`

⚠️ **Important**: Change this password immediately after first login in a production environment!

## 🚀 Getting Started

### Step 1: Login as Admin
1. Go to http://localhost:5000/login
2. Enter admin credentials
3. You'll be redirected to the admin dashboard

### Step 2: Explore the Admin Dashboard
From the admin dashboard, you can:
- View system statistics
- Manage donors
- Manage blood inventory
- Process blood requests
- Create donation campaigns
- View comprehensive reports
- Check demand predictions

### Step 3: Register Test Users

#### Register a Donor:
1. Logout from admin
2. Click "Register" on the homepage
3. Select "Donor" role
4. Fill in the form:
   - Username: `donor1`
   - Email: `donor1@example.com`
   - Password: `donor123`
   - Full Name: `John Doe`
   - Age: `25`
   - Gender: `Male`
   - Blood Group: `O+`
   - Phone: `1234567890`
   - Address: `123 Main St`
5. Submit and login

#### Register a Hospital:
1. Click "Register"
2. Select "Hospital" role
3. Fill in the form:
   - Username: `hospital1`
   - Email: `hospital1@example.com`
   - Password: `hospital123`
   - Hospital Name: `City General Hospital`
   - Contact Person: `Dr. Smith`
   - Phone: `0987654321`
   - Address: `456 Medical Ave`
4. Submit and login

### Step 4: Try Key Features

#### As Admin - Add Blood Unit:
1. Login as admin
2. Go to "Admin" → "Blood Inventory"
3. Click "Add Blood Unit"
4. Fill details:
   - Bag ID: `BAG20250001`
   - Select a donor
   - Blood Group: `O+`
   - Volume: `450` ml
   - Collection Date: Today's date
   - Expiry Date: (auto-calculated, 35 days later)
5. Submit

#### As Hospital - Request Blood:
1. Login as hospital
2. Click "Request Blood"
3. Fill patient details:
   - Patient Name: `Jane Smith`
   - Age: `30`
   - Phone: `5551234567`
   - Blood Group: `O+`
   - Units Needed: `2`
   - Priority: `Normal` or `Emergency`
   - Remarks: Optional notes
4. Submit request

#### As Admin - Process Request:
1. Login as admin
2. Dashboard shows pending requests
3. Click "Process" on the request
4. Review stock availability
5. Approve or reject with admin notes
6. Blood units automatically allocated if approved

#### As Donor - Register for Campaign:
1. Admin creates a campaign first
2. Login as donor
3. Go to "Campaigns"
4. Click "Register for Campaign"
5. View your registrations on dashboard

## 📊 Key Features to Explore

### 1. Reports Module (Admin Only)
Navigate to: Admin → Reports

Available reports:
- **Stock Report**: Real-time inventory with expiring units alert
- **Donor Report**: Complete donor statistics by blood group
- **Request Report**: All requests with status and trends
- **Demand Prediction**: AI-powered future demand forecasting

### 2. Donation Campaigns
- Admin creates campaigns with date, time, location
- Donors can register online
- Track participant count
- Manage campaign status

### 3. Demand Prediction
- Analyzes last 3 months of data
- Predicts demand levels (Very High, High, Medium, Low)
- Provides actionable recommendations
- Helps plan campaigns strategically

## 🎨 User Interface Features

- **Responsive Design**: Works on desktop, tablet, and mobile
- **Role-Based Dashboards**: Different views for Admin, Donor, Hospital
- **Interactive Charts**: Visual representation of data
- **Real-Time Updates**: Dashboard reflects current system state
- **Color-Coded Status**: Easy identification of request/unit status
- **Modal Dialogs**: Detailed information without page navigation

## 🔐 Security Features

1. **Password Encryption**: All passwords are hashed and secure
2. **Role-Based Access Control**: Users can only access their permitted pages
3. **Session Management**: Automatic logout after inactivity
4. **Audit Logging**: All critical operations are logged

## 🛑 Stopping the Application

To stop the Flask server:
```bash
# Find the process
ps aux | grep "python app.py"

# Kill the process (replace PID with actual process ID)
kill <PID>
```

Or simply press `Ctrl+C` in the terminal where the app is running.

## 🔄 Restarting the Application

```bash
cd /Users/akil/Desktop/bloodbank
source venv/bin/activate
python app.py
```

The application will be available at http://localhost:5000

## 📁 Project Files

```
bloodbank/
├── app.py              # Main application
├── models.py           # Database models
├── config.py           # Configuration
├── requirements.txt    # Dependencies
├── bloodbank.db       # SQLite database
├── venv/              # Virtual environment
├── templates/         # HTML templates
└── static/            # CSS, JS files
```

## 🗄️ Database

The SQLite database (`bloodbank.db`) is created automatically on first run with:
- 9 tables for complete blood bank management
- Default admin user pre-configured
- All relationships and constraints set up

## 📝 Sample Data

To quickly test the system, you can:
1. Register 5-10 donors with different blood groups
2. Add blood units for each donor
3. Register 2-3 hospitals
4. Create 2-3 donation campaigns
5. Submit 10-15 blood requests
6. Process requests (approve/reject)
7. View reports and predictions

## 🎯 Testing the 20-Minute Response Feature

1. Hospital submits blood request
2. Admin receives instant notification (visible on dashboard)
3. Admin processes request within 20 minutes
4. Hospital sees admin response immediately
5. System tracks response time

## 💡 Tips

1. **Blood Groups**: System supports A+, A-, B+, B-, O+, O-, AB+, AB-
2. **Blood Expiry**: Standard blood units expire in 35 days
3. **Request Status**: Pending → Approved/Rejected → Fulfilled
4. **Campaign Registration**: Donors can register for multiple campaigns
5. **Stock Alerts**: System highlights expiring units (within 7 days)

## 🆘 Troubleshooting

### Port 5000 Already in Use
```bash
# Change port in app.py
# Find this line at the bottom:
app.run(debug=True, port=5000)
# Change to:
app.run(debug=True, port=5001)
```

### Database Issues
```bash
# Delete and recreate database
rm bloodbank.db
python app.py
```

### Module Not Found Errors
```bash
# Ensure virtual environment is activated
source venv/bin/activate
# Reinstall dependencies
pip install -r requirements.txt
```

## 📚 Next Steps

1. Explore all three dashboards (Admin, Donor, Hospital)
2. Test the complete blood request workflow
3. Create campaigns and register donors
4. Generate and view all reports
5. Check demand prediction with sample data
6. Customize the system for your needs

## 🎉 You're All Set!

Your Blood Bank Management System is fully operational. Start by logging in as admin and exploring the features!

**Application URL**: http://localhost:5000  
**Admin Login**: admin / admin123

---

For detailed documentation, see `README.md`

