
# Placement Portal Application

A full-stack Placement Management System developed to streamline campus recruitment activities by providing a centralized platform for students, recruiters, and administrators.

The application enables students to apply for placement opportunities, companies to manage recruitment drives, and administrators to oversee the entire placement process through dedicated role-based dashboards.

## Features

### Student Portal

* Student registration and authentication
* Profile management
* Resume upload functionality
* Browse available placement drives
* Apply for eligible job opportunities
* Track application status

### Company Portal

* Company registration and login
* Create and manage placement drives
* Define eligibility criteria
* View and manage student applications

### Admin Portal

* Monitor platform activity
* Manage students and companies
* Oversee placement drives
* Administrative dashboard for system management

## Tech Stack

**Backend**

* Python
* Flask
* SQLAlchemy

**Frontend**

* HTML5
* CSS3
* Jinja2

**Database**

* SQLite

## System Features

* Role-based access control
* Secure password authentication
* Resume management system
* Dynamic placement drive creation
* Application tracking
* Relational database design
* Responsive user interface

## Project Structure

```text
PlacementPortalApplication/
│
├── app.py
├── init_db.py
├── requirements.txt
├── static/
├── templates/
│   ├── admin/
│   ├── company/
│   └── student/
└── instance/
```

## Installation

1. Clone the repository

```bash
git clone https://github.com/<your-username>/PlacementPortalApplication.git
```

2. Navigate to the project directory

```bash
cd PlacementPortalApplication
```

3. Install dependencies

```bash
pip install -r requirements.txt
```

4. Initialize the database

```bash
python init_db.py
```

5. Run the application

```bash
python app.py
```

6. Open your browser and visit

```text
http://127.0.0.1:5000
```

## Future Improvements

* Email notifications
* Interview scheduling module
* Analytics dashboard
* Automated eligibility filtering
* Export reports functionality
* Enhanced UI/UX


<your-name>
