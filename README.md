# EMP_KK
examination management portal
Examination Management Portal (EMP)
A role-based web application for managing courses, examinations,
examiner availability, student slot bookings, and examination
evaluation.
Project Overview
Educational institutions often manage examinations through spreadsheets,
emails, and manual coordination. This can make it difficult to
coordinate examination schedules, examiner availability, student
bookings, and evaluation records.

The Examination Management Portal (EMP) provides a centralized
platform where administrators, examiners, and students can perform
examination-related activities according to their roles.
User Roles
Administrator
The administrator is the pre-existing superuser who manages the
examination system.
- Create, edit, and manage courses.
- Create and manage examinations and their timelines.
- Manage examination rubrics.
- Manage departments.
- Approve or reject examiner registrations.
- View examination slots and student bookings.
- Reschedule bookings and change the examiner/slot assigned to an
  individual booking.
- View and search students, examiners, courses, examinations, and
  bookings.
- Monitor system statistics through the admin dashboard.
Examiner
Examiners are faculty members who conduct examinations and evaluate
students.
- Register and log in.
- Wait for administrator approval before accessing the examiner
  dashboard.
- View assigned examinations.
- Create examination slots during the permitted slot-creation period.
- Update or manage slots according to examination booking rules.
- View students booked into their slots.
- Evaluate eligible students using examination rubrics.
- Submit marks and remarks.
Student
Students use the portal to find examinations and manage their bookings.
- Register and log in.
- View, search, and filter available examinations and slots.
- Book available examination slots.
- Cancel bookings before the permitted deadline.
- View booking status, examination schedules, and booking history.
- View published results and feedback when available.
- Manage profile information.
Main Modules
  Module                              Description
  Authentication                      Login, registration, password
verification, and role-based access

  Department Management               Add and manage departments used for
courses and examiner assignment

  Course Management                   Create, update, and manage academic
courses

  Examination Management              Create examinations and configure
timelines

  Rubric Management                   Define examination evaluation
criteria

  Slot Management                     Allow examiners to create and
manage examination slots

  Booking Management                  Allow students to book or cancel
slots

  Examiner Reassignment               Allow the administrator to move an
individual booking to another
eligible examiner slot

  Evaluation                          Record student marks and remarks
against examination criteria
Dashboards                          Display role-specific information
and administrative statistics
Examination Workflow
1. The administrator creates departments, courses, and examinations.
2. The administrator configures slot-creation and student-booking
   periods.
3. Examiners register and wait for administrator approval.
4. Approved examiners create slots for examinations during the
   permitted period.
5. Students browse examinations and book available slots during the
   booking period.
6. The administrator can view bookings and reassign a booking to
   another eligible slot when required.
7. Examiners view students booked into their slots and evaluate them
   using the examination rubric.
8. Students can view their booking history and published results or
   feedback when available.
Technology Stack
- Backend: Python, Flask
- Templating: Jinja2
- Frontend: HTML, CSS, Bootstrap 5
- Database: SQLite
- ORM: SQLAlchemy
- Authentication utilities: Werkzeug password hashing and Flask
  session-based authentication
JavaScript is not used to implement the core application requirements.
The application is intended to run locally.
Project Structure
A typical structure is shown below. Adjust filenames to match the final
submitted project.

EMP/
├── app.py
├── requirements.txt
├── README.md
├── instance/
│   └── emp.db
├── static/
│   └── css/
│       └── style.css
└── templates/
    ├── base.html
    ├── index.html
    ├── login.html
    ├── register.html
    ├── admin/
    │   ├── admin_dashboard.html
    │   ├── manage_departments.html
    │   └── ...
    ├── examiner/
    │   └── ...
    └── student/
        └── ...
Installation and Setup
Prerequisites
- Python 3.10 or later, or a version compatible with the project's
  dependencies
- pip
1. Get the project
git clone <repository-url>
cd EMP
If the project is already downloaded, open a terminal in its directory.
2. Create and activate a virtual environment
Windows:
python -m venv venv
venv\Scripts\activate
macOS / Linux:
python3 -m venv venv
source venv/bin/activate
3. Install dependencies
pip install -r requirements.txt
If a requirements.txt file has not yet been created, install the
packages used by the application. For example:
pip install Flask Flask-SQLAlchemy
Use the actual dependency list from the final project.
4. Initialize the database
The application uses SQLite. Database tables must be created
programmatically from the SQLAlchemy models (for example, with
db.create_all() inside an application context).

No manual database creation through a database browser is required.
Follow the initialization code in app.py.
5. Run the application
python app.py
Open the local address shown in the terminal, commonly:
http://127.0.0.1:5000/
Database Design
The database is implemented using SQLAlchemy models and SQLite.

The main entities described by the project design are:
- User: Login details, role, contact information, department, and
  account status. Admin, examiner, and student accounts are
  distinguished by role.
- Department: Department names used by courses and examiners.
- Course: Course code, course name, description, status, and
  department.
- Examination: Course reference, examination name and type,
  duration, maximum marks, timelines, and status.
- Rubric: Evaluation criteria, maximum marks, weightage, and
  description for an examination.
- ExamSlot: Examination and examiner references, date, time,
  capacity, available seats, and status.
- Booking: Student and slot references, booking date, and booking
  status.
Main Relationships
- One course can have multiple examinations.
- One examination can have multiple rubrics.
- One examination can have multiple slots.
- One examiner can create multiple slots.
- One slot can have multiple student bookings, subject to its
  capacity.
- One student can have multiple bookings.
- Each booking belongs to one student and one examination slot.

  Important Business Rules
- Admin accounts are created before use; public admin registration is
  not permitted.
- Examiners must be approved by the administrator before accessing
  examiner functionality.
- Examiners can create slots only during the examination's
  slot-creation period.
- Students can book slots only during the examination's booking
  period.
- A slot must not be booked beyond its maximum capacity.
- Full slots must not accept additional bookings.
- A student must not hold duplicate active bookings for the same
  examination.
- Students can cancel bookings only before the configured deadline.
- Examiners can evaluate only students booked into their own slots.
- Examiner reassignment must use an eligible slot for the same
  examination and maintain correct seat availability.
Security and Validation
- Routes are protected according to user roles.
- Passwords should be stored as password hashes, not plain text.
- Form data is validated on the backend before database changes are
  committed.
- Booking ownership and examiner-slot eligibility are checked before
  sensitive actions.
- Booking and slot-availability updates should be committed
  consistently.
Local Demonstration Checklist
Prepare the following test data before recording or demonstrating the
application:
1. A pre-existing administrator account.
2. At least one department, course, and examination.
3. Approved examiner accounts from the relevant department.
4. Examination slots created by examiners.
5. Student accounts and sample bookings.
6. Rubrics and evaluation data, if demonstrating evaluation.
Use test accounts and sample data. Do not include real passwords or
secret keys in the repository.

Project: Examination Management Portal (EMP)
Database: SQLite
Framework: Flask
