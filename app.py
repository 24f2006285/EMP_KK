
from flask import Flask, render_template, request, session, url_for, redirect, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///emp.db"
app.config["SECRET_KEY"] = "emp-secret-key"

db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer,primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    password = db.Column(db.String(100),nullable=False, unique=True)
    email = db.Column(db.String(100),nullable=False)
    role = db.Column(db.String(20),nullable=False)
    contact = db.Column(db.String(20),nullable=True)
    department = db.Column(db.String(100),nullable=True)
    status = db.Column(db.String(20),default="Pending")
    
class Course(db.Model):
    course_id = db.Column(db.Integer, primary_key=True)
    course_code = db.Column(db.String(50), nullable=False, unique=True)
    course_name = db.Column(db.String(50), nullable=False)
    course_description = db.Column(db.Text,nullable=True)
    course_status = db.Column(db.String(20),default="Active")

class Examination(db.Model):
    exam_id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer,db.ForeignKey("course.course_id"), nullable=False)
    course = db.relationship("Course", backref="examinations")
    exam_name = db.Column(db.String(50), nullable=False)
    exam_type = db.Column(db.String(50),nullable=True)
    duration = db.Column(db.Integer, nullable=False)
    max_marks = db.Column(db.Integer, nullable=False)
    slot_creation_start_date = db.Column(db.Date,nullable=False)
    slot_creation_end_date = db.Column(db.Date, nullable = False)
    slot_booking_start_date = db.Column(db.Date,nullable=False)
    slot_booking_end_date = db.Column(db.Date, nullable = False)
    status = db.Column(db.String(20), nullable=False)

class Rubric(db.Model):
    rubric_id = db.Column(db.Integer,primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey("examination.exam_id"), nullable=False)
    criterion_name = db.Column(db.String(100),nullable=False)
    weightage = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text, nullable=False)

class ExamSlot(db.Model):
    slot_id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey("examination.exam_id"), nullable=False)
    examiner_id = db.Column(db.Integer, db.ForeignKey("user.id"),nullable=False)
    date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.String(10), nullable=False)
    end_time = db.Column(db.String(10),nullable=False)
    max_student_capacity = db.Column(db.Integer, nullable=False, default=1)
    available_seats = db.Column(db.Integer,nullable=False)
    status = db.Column(db.String(20),nullable=False)
    exam = db.relationship("Examination", backref="slots")
    examiner = db.relationship("User", backref="exam_slots")

class Booking(db.Model):
    booking_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("user.id"),nullable=False)
    slot_id = db.Column(db.Integer, db.ForeignKey("exam_slot.slot_id"),nullable=False)
    booking_date = db.Column(db.DateTime,nullable=False)
    status = db.Column(db.String(20),nullable=False)
    student = db.relationship("User", backref="bookings")
    slot = db.relationship("ExamSlot", backref="bookings")

class Evaluation(db.Model):
    evaluation_id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer,db.ForeignKey("booking.booking_id"),nullable=False)
    marks_obtained = db.Column(db.Float,nullable=False)
    remarks = db.Column(db.Text, nullable=True)
    evaluation_date = db.Column(db.DateTime,nullable=False)
    booking = db.relationship("Booking", backref="evaluation")
    scores = db.relationship("EvaluationScore", backref="evaluation", cascade="all, delete-orphan")
    
class EvaluationScore(db.Model):
    score_id = db.Column(db.Integer, primary_key=True)
    evaluation_id = db.Column(db.Integer,db.ForeignKey("evaluation.evaluation_id"),nullable=False)
    rubric_id = db.Column(db.Integer,db.ForeignKey("rubric.rubric_id"),nullable=False)
    marks_obtained = db.Column(db.Float,nullable=False)
    rubric = db.relationship("Rubric",backref="evaluation_scores")

def login_required(f):
    @wraps(f)
    def decorated_function(*args,**kwargs):
        if "user_id" not in session:
            flash("Please login first.","warning")
            return redirect(url_for("login"))
        return f(*args,**kwargs)
    return decorated_function

def role_required(required_role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args,**kwargs):
            if session.get("role") != required_role:
                flash("You are not authorized to access this page.","danger")
                return redirect(url_for("login"))
            return f(*args,**kwargs)
        return decorated_function
    return decorator

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        contact = request.form.get("contact")
        department = request.form.get("department")
        role = request.form.get("role")

        if User.query.filter_by(username=username).first():
            flash("This User already exists.","danger")
            return redirect(url_for("register"))
        if role == "examiner":
            status = "Pending"
        elif role == "student":
            status = "Active"
        else:
            flash("Invalid role selected.","danger")
            
        hashed_password = generate_password_hash(password)
        
        new_user = User(
            username=username,
            password=password,
            email=email,
            contact=contact,
            role=role,
            department=department,
            status=status
        )
        db.session.add(new_user)
        db.session.commit()
        
        if role == 'examiner':
            flash('Registration submitted! Please wait for Admin approval.','info')
        else:
            flash('Registration successful! Please log in.','succes')
        
        return redirect(url_for('login'))

    return render_template("register.html")

@app.route("/login",methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        if not user:
            flash("Invalid username or password.","danger")
            return redirect(url_for("login"))
        if not check_password_hash(user.password,password):
            flash("Invalid username or password.","danger")
            return redirect(url_for("login"))
        
        if user.status == "Pending":
            flash("Your account is waiting for Admin approval.", "warning")
            return redirect(url_for("login"))
        if user.status == "Rejected":
            flash("Your examiner registration has been rejected.", "danger")
            return redirect(url_for("login"))
        session["user_id"] = user.id
        session["role"] = user.role
        session["username"] = user.username
        
        if user.role == "student":
            return redirect(url_for("student_dashboard"))
        elif user.role == "examiner":
            return redirect(url_for("examiner_dashboard"))
        elif user.role == "admin":
            return redirect(url_for("admin_dashboard"))

    return render_template("login.html")

#admin functionalities
@app.route("/admin/admin_dashboard")
@login_required
@role_required("admin")
def admin_dashboard():
    total_courses = Course.query.count()
    total_examinations = Examination.query.count()
    total_examiners = User.query.filter_by(role="examiner").count()
    total_students = User.query.filter_by(role="student").count()
    total_slots = ExamSlot.query.count()
    total_bookings = Booking.query.count()
    
    search = request.args.get("search","").strip()
    
    students = []
    examiners = []
    courses = []
    examinations = []
    
    if search:
        students = User.query.filter(
            User.role == "student",
            db.or_(User.username.ilike(f"%{search}%"),User.email.ilike(f"%{search}%"))).all()
        examiners = User.query.filter(
            User.role == "examiner",
            db.or_(User.username.ilike(f"%{search}%"),User.email.ilike(f"%{search}%"))).all()

        courses = Course.query.filter(
            db.or_(Course.course_code.ilike(f"%{search}%"),Course.course_name.ilike(f"%{search}%"))).all()

        examinations = Examination.query.filter(
            db.or_(Examination.exam_name.ilike(f"%{search}%"),Examination.exam_type.ilike(f"%{search}%"))).all()
    
    return render_template(
        "admin/admin_dashboard.html",
        total_courses=total_courses,
        total_examinations=total_examinations,
        total_examiners=total_examiners,
        total_students=total_students,
        total_slots=total_slots,
        total_bookings=total_bookings,
        search=search,
        students=students,
        examiners=examiners,
        courses=courses,
        examinations=examinations
    )

@app.route("/admin/add_course", methods=["GET", "POST"])
@login_required
@role_required("admin")
def add_course():

    if request.method == "POST":

        course_code = request.form.get("course_code")
        course_name = request.form.get("course_name")
        course_description = request.form.get("course_description")

        # check duplicate course code
        if Course.query.filter_by(course_code=course_code).first():
            flash("This course code already exists.", "danger")
            return redirect(url_for("add_course"))

        new_course = Course(course_code=course_code,course_name=course_name,course_description=course_description)

        db.session.add(new_course)
        db.session.commit()

        flash("Course added successfully.", "success")

        return redirect(url_for("manage_courses"))

    return render_template("admin/add_course.html")

@app.route("/admin/edit_course/<int:course_id>", methods=["GET", "POST"])
@login_required
@role_required("admin")
def edit_course(course_id):

    course = Course.query.get_or_404(course_id)

    if request.method == "POST":

        course.course_code = request.form.get("course_code")
        course.course_name = request.form.get("course_name")
        course.course_description = request.form.get("course_description")

        db.session.commit()
        
        flash("Course updated successfully.", "success")
        return redirect(url_for("manage_courses"))

    return render_template("admin/edit_course.html",course=course)

@app.route("/admin/manage_examinations")
@login_required
@role_required("admin")
def manage_examinations():

    examinations = Examination.query.all()
    return render_template("admin/manage_examinations.html",examinations=examinations)

@app.route("/admin/manage_examiners")
@login_required
@role_required("admin")
def manage_examiners():

    examiners = User.query.filter_by(role="examiner",status="Pending").all()

    return render_template("admin/manage_examiners.html",examiners=examiners)

@app.route("/admin/add_examinations", methods=["GET", "POST"])
@login_required
@role_required("admin")
def add_examinations():

    if request.method == "POST":

        course_id = request.form.get("course_id")
        exam_name = request.form.get("exam_name")
        exam_type = request.form.get("exam_type")
        duration = request.form.get("duration")
        max_marks = request.form.get("max_marks")

        slot_creation_start_date = request.form.get("slot_creation_start_date")
        slot_creation_end_date = request.form.get("slot_creation_end_date")

        slot_booking_start_date = request.form.get("slot_booking_start_date")
        slot_booking_end_date = request.form.get("slot_booking_end_date")

        status = request.form.get("status")

        new_examination = Examination(
            course_id=int(course_id),
            exam_name=exam_name,
            exam_type=exam_type,
            duration=int(duration),
            max_marks=int(max_marks),
            slot_creation_start_date=datetime.strptime(slot_creation_start_date, "%Y-%m-%d").date(),
            slot_creation_end_date=datetime.strptime(slot_creation_end_date, "%Y-%m-%d").date(),
            slot_booking_start_date=datetime.strptime(slot_booking_start_date, "%Y-%m-%d").date(),
            slot_booking_end_date=datetime.strptime(slot_booking_end_date, "%Y-%m-%d").date(),
            status=status)

        db.session.add(new_examination)
        db.session.commit()

        flash("Examination added successfully.", "success")
        return redirect(url_for("manage_examinations"))

    courses = Course.query.all()

    return render_template("admin/add_examinations.html",courses=courses)

@app.route("/admin/edit_examinations/<int:exam_id>", methods=["GET", "POST"])
@login_required
@role_required("admin")
def edit_examinations(exam_id):

    examination = Examination.query.get_or_404(exam_id)

    if request.method == "POST":

        examination.course_id = int(request.form.get("course_id"))
        examination.exam_name = request.form.get("exam_name")
        examination.exam_type = request.form.get("exam_type")
        examination.duration = int(request.form.get("duration"))
        examination.max_marks = int(request.form.get("max_marks"))

        examination.slot_creation_start_date = datetime.strptime(request.form.get("slot_creation_start_date"),"%Y-%m-%d").date()
        examination.slot_creation_end_date = datetime.strptime(request.form.get("slot_creation_end_date"),"%Y-%m-%d").date()

        examination.slot_booking_start_date = datetime.strptime(request.form.get("slot_booking_start_date"),"%Y-%m-%d").date()
        examination.slot_booking_end_date = datetime.strptime(request.form.get("slot_booking_end_date"),"%Y-%m-%d").date()

        examination.status = request.form.get("status")

        db.session.commit()

        flash("Examination updated successfully.", "success")
        return redirect(url_for("manage_examinations"))

    courses = Course.query.all()

    return render_template("admin/edit_examinations.html",examination=examination,courses=courses)
    
@app.route("/admin/examinations/<int:exam_id>/rubrics")
@login_required
@role_required("admin")
def manage_rubrics(exam_id):

    examination = Examination.query.get_or_404(exam_id)

    rubrics = Rubric.query.filter_by(exam_id=exam_id).all()

    return render_template("admin/rubrics.html",examination=examination,rubrics=rubrics)
    
@app.route("/admin/examinations/<int:exam_id>/add_rubrics", methods=["GET", "POST"])
@login_required
@role_required("admin")
def add_rubrics(exam_id):

    examination = Examination.query.get_or_404(exam_id)

    if request.method == "POST":

        criterion_name = request.form.get("criterion_name")
        weightage = request.form.get("weightage")
        description = request.form.get("description")

        new_rubric = Rubric(exam_id=exam_id,criterion_name=criterion_name,weightage=float(weightage),description=description)

        db.session.add(new_rubric)
        db.session.commit()

        flash("Rubric added successfully.", "success")

        return redirect(url_for("manage_rubrics", exam_id=exam_id))

    return render_template("admin/add_rubrics.html",examination=examination)

@app.route("/admin/edit_rubrics<int:rubric_id>", methods=["GET", "POST"])
@login_required
@role_required("admin")
def edit_rubrics(rubric_id):

    rubric = Rubric.query.get_or_404(rubric_id)

    if request.method == "POST":

        rubric.criterion_name = request.form.get("criterion_name")
        rubric.max_marks = float(request.form.get("max_marks"))
        rubric.weightage = float(request.form.get("weightage"))
        rubric.description = request.form.get("description")

        db.session.commit()

        flash("Rubric updated successfully.", "success")

        return redirect(url_for("manage_rubrics", exam_id=rubric.exam_id))

    examination = Examination.query.get_or_404(rubric.exam_id)

    return render_template("admin/edit_rubrics.html",rubric=rubric,examination=examination)

@app.route("/admin/examiner/approve/<int:examiner_id>")
@login_required
@role_required("admin")
def approve_examiner(examiner_id):

    examiner = User.query.get_or_404(examiner_id)
    examiner.status = "Active"

    db.session.commit()

    flash("Examiner approved successfully.", "success")
    return redirect(url_for("manage_examiners"))

@app.route("/admin/examiner/reject/<int:examiner_id>")
@login_required
@role_required("admin")
def reject_examiner(examiner_id):

    examiner = User.query.get_or_404(examiner_id)
    examiner.status = "Rejected"

    db.session.commit()

    flash("Examiner registration rejected.", "warning")
    return redirect(url_for("manage_examiners"))

@app.route("/admin/courses")
@login_required
@role_required("admin")
def manage_courses():

    courses = Course.query.all()
    return render_template("admin/courses.html",courses=courses)

@app.route("/admin/slots")
@login_required
@role_required("admin")
def admin_slots():

    slots = ExamSlot.query.order_by(ExamSlot.date.asc(),ExamSlot.start_time.asc()).all()
    return render_template("admin/slots.html",slots=slots)

@app.route("/admin/bookings")
@login_required
@role_required("admin")
def admin_bookings():

    bookings = Booking.query.order_by(Booking.booking_date.desc()).all()
    return render_template("admin/bookings.html",bookings=bookings)

@app.route("/admin/reschedule_booking/<int:booking_id>",methods=["GET", "POST"])
@login_required
@role_required("admin")
def reschedule_booking(booking_id):

    booking = Booking.query.get_or_404(booking_id)

    # only active bookings can be rescheduled
    if booking.status != "Booked":
        flash("Only active bookings can be rescheduled.","danger")
        return redirect(url_for("admin_bookings"))

    current_slot = booking.slot

    if request.method == "POST":

        new_slot_id = request.form.get("slot_id")
        new_slot = ExamSlot.query.get_or_404(int(new_slot_id))

        # New slot must be active
        if new_slot.status != "Active":
            flash("The selected slot is not available.","danger")
            return redirect(url_for("reschedule_booking",booking_id=booking_id))

        # New slot must have a seat
        if new_slot.available_seats <= 0:
            flash("The selected slot is already full.","danger")
            return redirect(url_for("reschedule_booking",booking_id=booking_id))

        # Return seat to old slot
        current_slot.available_seats += 1

        # Take seat from new slot
        new_slot.available_seats -= 1

        # Move booking
        booking.slot_id = new_slot.slot_id

        db.session.commit()

        flash("Booking rescheduled successfully.","success")

        return redirect(url_for("admin_bookings"))

    # Show active slots having available seats
    available_slots = ExamSlot.query.filter(ExamSlot.status == "Active",ExamSlot.available_seats > 0).all()

    return render_template("admin/reschedule_booking.html",booking=booking,available_slots=available_slots)

@app.route("/admin/change_examiner/<int:booking_id>",methods=["GET", "POST"])
@login_required
@role_required("admin")
def change_examiner(booking_id):

    booking = Booking.query.get_or_404(booking_id)

    if booking.status != "Booked":
        flash("Only active bookings can be reassigned.","danger")
        return redirect(url_for("admin_bookings"))

    current_slot = booking.slot
    examination = current_slot.exam

    if request.method == "POST":

        new_slot_id = request.form.get("slot_id")
        new_slot = ExamSlot.query.get_or_404(int(new_slot_id))

        # Same examination check
        if new_slot.exam_id != examination.exam_id:
            flash("The new slot must belong to the same examination.","danger")
            return redirect(url_for("change_examiner",booking_id=booking_id))

        # Slot availability check
        if new_slot.status != "Active":
            flash("The selected slot is not active.","danger")
            return redirect(url_for("change_examiner",booking_id=booking_id))

        if new_slot.available_seats <= 0:
            flash("The selected examiner's slot is full.","danger")
            return redirect( url_for("change_examiner",booking_id=booking_id))

        # return seat to old slot
        current_slot.available_seats += 1

        # take seat from new slot
        new_slot.available_seats -= 1

        # move booking to new examiner's slot
        booking.slot_id = new_slot.slot_id

        db.session.commit()

        flash("Examiner changed successfully.","success")
        return redirect(url_for("admin_bookings"))

    # Only slots belonging to the same examination
    # and having available seats are shown.
    available_slots = ExamSlot.query.filter(
        ExamSlot.exam_id == examination.exam_id,
        ExamSlot.status == "Active",
        ExamSlot.available_seats > 0).all()

    return render_template("admin/change_examiner.html",booking=booking,available_slots=available_slots)

#examiner functionalities

@app.route("/examiner/examiner_dashboard")
@login_required
@role_required("examiner")
def examiner_dashboard():

    examiner_id = session["user_id"]
    total_examinations = Examination.query.filter_by(status="Active").count()
    total_slots = ExamSlot.query.filter_by(examiner_id=examiner_id).count()

    total_bookings = (
        Booking.query
        .join(ExamSlot)
        .filter(
            ExamSlot.examiner_id == examiner_id,
            Booking.status.in_(["Booked", "Evaluated"])).count())

    pending_evaluations = (
        Booking.query
        .join(ExamSlot)
        .filter(
            ExamSlot.examiner_id == examiner_id,
            Booking.status == "Booked").count())

    return render_template(
        "examiner/examiner_dashboard.html",
        total_examinations=total_examinations,
        total_slots=total_slots,
        total_bookings=total_bookings,
        pending_evaluations=pending_evaluations
    )

@app.route("/examiner/examiner_slots")
@login_required
@role_required("examiner")
def examiner_slots():

    examiner_id = session["user_id"]
    slots = ExamSlot.query.filter_by(examiner_id=examiner_id).all()
    return render_template("examiner/examiner_slots.html",slots=slots)

@app.route("/examiner/slots/create", methods=["GET", "POST"])
@login_required
@role_required("examiner")
def create_slot():

    examiner_id = session["user_id"]

    if request.method == "POST":

        exam_id = request.form.get("exam_id")
        date = request.form.get("date")
        start_time = request.form.get("start_time")
        end_time = request.form.get("end_time")
        max_student_capacity = request.form.get("max_student_capacity")

        # Get examination
        examination = Examination.query.get_or_404(int(exam_id))

        # Convert slot date
        slot_date = datetime.strptime(
            date,
            "%Y-%m-%d"
        ).date()

        # Check slot creation period
        if slot_date < examination.slot_creation_start_date or \
        slot_date > examination.slot_creation_end_date:

            flash(
                "Slot date must be within the slot creation period.",
                "danger"
            )

            return redirect(url_for("create_slot"))

        # Convert start and end time
        start = datetime.strptime(
            start_time,
            "%H:%M"
        ).time()

        end = datetime.strptime(
            end_time,
            "%H:%M"
        ).time()

        # Check time order
        if end <= start:

            flash(
                "End time must be later than start time.",
                "danger"
            )

            return redirect(url_for("create_slot"))

        # Find existing slots of this examiner on the same date
        existing_slots = ExamSlot.query.filter_by(
            examiner_id=examiner_id,
            date=slot_date
        ).all()

        # Check overlapping slots
        for slot in existing_slots:

            existing_start = datetime.strptime(slot.start_time,"%H:%M").time()

            existing_end = datetime.strptime(slot.end_time,"%H:%M").time()

            if start < existing_end and end > existing_start:

                flash(
                    "This slot overlaps with an existing slot.",
                    "danger"
                )

                return redirect(url_for("create_slot"))

        # Create new slot
        new_slot = ExamSlot(
            exam_id=int(exam_id),
            examiner_id=examiner_id,
            date=slot_date,
            start_time=start_time,
            end_time=end_time,
            max_student_capacity=int(max_student_capacity),
            available_seats=int(max_student_capacity),
            status="Active"
        )

        db.session.add(new_slot)
        db.session.commit()

        flash(
            "Exam slot created successfully.",
            "success"
        )

        return redirect(url_for("examiner_slots"))

    # Get active examinations for dropdown
    examinations = Examination.query.filter_by(
        status="Active"
    ).all()

    return render_template(
        "examiner/create_slot.html",
        examinations=examinations
    )

@app.route("/examiner/edit_slot/<int:slot_id>",methods=["GET", "POST"])
@login_required
@role_required("examiner")
def edit_slot(slot_id):

    examiner_id = session["user_id"]
    slot = ExamSlot.query.get_or_404(slot_id)

    # Examiner can edit only their own slot
    if slot.examiner_id != examiner_id:
        flash("You are not authorized to edit this slot.","danger")
        return redirect(url_for("examiner_slots"))

    # Slot cannot be edited if already booked
    if len(slot.bookings) > 0:
        flash("This slot cannot be edited because a student has already booked it.","danger")
        return redirect(url_for("examiner_slots"))

    if request.method == "POST":

        date = request.form.get("date")
        start_time = request.form.get("start_time")
        end_time = request.form.get("end_time")
        max_student_capacity = request.form.get("max_student_capacity")

        examination = slot.exam

        slot_date = datetime.strptime(date,"%Y-%m-%d").date()

        # Check slot creation period
        if (slot_date < examination.slot_creation_start_date or slot_date > examination.slot_creation_end_date):
            flash("Slot date must be within the slot creation period.","danger")
            return redirect(url_for("edit_slot",slot_id=slot_id))

        start = datetime.strptime(start_time,"%H:%M").time()
        end = datetime.strptime(end_time,"%H:%M").time()

        if end <= start:
            flash("End time must be later than start time.","danger")
            return redirect(url_for("edit_slot",slot_id=slot_id))

        # Check overlap with other slots
        existing_slots = ExamSlot.query.filter(
            ExamSlot.examiner_id == examiner_id,
            ExamSlot.date == slot_date,
            ExamSlot.slot_id != slot_id
        ).all()

        for existing_slot in existing_slots:

            existing_start = datetime.strptime(existing_slot.start_time,"%H:%M").time()

            existing_end = datetime.strptime(existing_slot.end_time,"%H:%M").time()

            if (start < existing_end and end > existing_start):
                flash("This slot overlaps with another existing slot.","danger")
                return redirect(url_for("edit_slot",slot_id=slot_id))

        slot.date = slot_date
        slot.start_time = start_time
        slot.end_time = end_time
        slot.max_student_capacity = int(max_student_capacity)
        slot.available_seats = int(max_student_capacity)

        db.session.commit()

        flash("Exam slot updated successfully.","success")
        return redirect(url_for("examiner_slots"))

    return render_template("examiner/edit_slot.html",slot=slot)

    
@app.route("/examiner/delete_slot/<int:slot_id>")
@login_required
@role_required("examiner")
def delete_slot(slot_id):

    examiner_id = session["user_id"]
    slot = ExamSlot.query.get_or_404(slot_id)

    # Only slot owner can remove it
    if slot.examiner_id != examiner_id:
        flash("You are not authorized to remove this slot.","danger")
        return redirect(url_for("examiner_slots"))

    # Do not remove booked slots
    if len(slot.bookings) > 0:
        flash("This slot cannot be removed because a student has already booked it.","danger")
        return redirect(url_for("examiner_slots"))

    db.session.delete(slot)
    db.session.commit()

    flash("Exam slot removed successfully.","success")

    return redirect(url_for("examiner_slots"))

@app.route("/examiner/slots/<int:slot_id>/students")
@login_required
@role_required("examiner")
def slot_students(slot_id):

    examiner_id = session["user_id"]

    slot = ExamSlot.query.get_or_404(slot_id)

    if slot.examiner_id != examiner_id:
        flash("You are not authorized to view this slot.","danger")
        return redirect(url_for("examiner_slots"))

    bookings = Booking.query.filter_by(slot_id=slot_id,status="Booked").all()

    return render_template("examiner/slot_students.html",slot=slot,bookings=bookings)

@app.route("/examiner/evaluate/<int:booking_id>", methods=["GET", "POST"])
@login_required
@role_required("examiner")
def evaluate_student(booking_id):

    examiner_id = session["user_id"]
    booking = Booking.query.get_or_404(booking_id)
    slot = booking.slot

    # Check that this examiner owns the slot
    if slot.examiner_id != examiner_id:
        flash("You are not authorized to evaluate this student.","danger")
        return redirect(url_for("examiner_slots"))

    # Only booked students can be evaluated
    if booking.status != "Booked":
        flash("This booking is not available for evaluation.","danger")
        return redirect(url_for("slot_students",slot_id=slot.slot_id))

    examination = slot.exam

    rubrics = Rubric.query.filter_by(exam_id=examination.exam_id).all()

    # Save Evaluation
    if request.method == "POST":
        total_marks = 0
        scores = []
        for rubric in rubrics:
            value = request.form.get(f"rubric_{rubric.rubric_id}")

            try:
                marks = float(value)
            except (TypeError, ValueError):
                flash("Please enter valid marks for every criterion.","danger")
                return redirect(url_for("evaluate_student",booking_id=booking_id))

            # Marks cannot be negative
            if marks < 0:
                flash("Marks cannot be negative.","danger")
                return redirect(url_for("evaluate_student",booking_id=booking_id))

            # Marks cannot exceed criterion weightage
            if marks > rubric.weightage:
                flash(
                    f"Marks for {rubric.criterion_name} "
                    f"cannot exceed {rubric.weightage}.","danger")
                return redirect(url_for("evaluate_student",booking_id=booking_id))
            total_marks += marks
            scores.append({"rubric_id": rubric.rubric_id,"marks": marks})
        remarks = request.form.get("remarks")

        # Create Evaluation
        evaluation = Evaluation(
            booking_id=booking_id,
            marks_obtained=total_marks,
            remarks=remarks,
            evaluation_date=datetime.now()
        )

        db.session.add(evaluation)
        db.session.flush()

        # Create individual rubric scores
        for score in scores:

            evaluation_score = EvaluationScore(
                evaluation_id=evaluation.evaluation_id,
                rubric_id=score["rubric_id"],
                marks_obtained=score["marks"]
            )
            db.session.add(evaluation_score)

        # Mark booking as evaluated
        booking.status = "Evaluated"
        db.session.commit()
        flash("Student evaluated successfully.","success")
        return redirect(url_for("slot_students",slot_id=slot.slot_id))

    # GET request

    return render_template(
        "examiner/evaluate_student.html",
        booking=booking,
        slot=slot,
        examination=examination,
        rubrics=rubrics
    )


@app.route("/examiner/evaluation-history")
@login_required
@role_required("examiner")
def evaluation_history():

    examiner_id = session["user_id"]
    evaluations = (
        Evaluation.query
        .join(Booking)
        .join(ExamSlot)
        .filter(ExamSlot.examiner_id == examiner_id)
        .order_by(Evaluation.evaluation_date.desc())
        .all()
    )
    return render_template("examiner/evaluation_history.html",evaluations=evaluations) 

#student functionalities
@app.route("/student/student_dashboard")
@login_required
@role_required("student")
def student_dashboard():
    return render_template("student/student_dashboard.html")


@app.route("/student/slots")
@login_required
@role_required("student")
def available_slots():
    
    search = request.args.get("search", "").strip()
    exam_type = request.args.get("exam_type", "").strip()

    query = ExamSlot.query.filter(
        ExamSlot.status == "Active",
        ExamSlot.available_seats > 0)

    if search:
        query = query.join(Examination).join(Course).filter(
            db.or_(
                Examination.exam_name.ilike(f"%{search}%"),
                Course.course_name.ilike(f"%{search}%")
            )
        )

    if exam_type:
        query = query.filter(Examination.exam_type == exam_type)
        slots = query.all()
    exam_types = db.session.query(Examination.exam_type).filter(Examination.exam_type.isnot(None)).distinct().all()

    exam_types = [
        item[0]
        for item in exam_types]

    return render_template(
        "student/available_slots.html",
        slots=slots,
        search=search,
        exam_type=exam_type,
        exam_types=exam_types
    )

@app.route("/student/book_slot/<int:slot_id>", methods=["GET", "POST"])
@login_required
@role_required("student")
def book_slot(slot_id):

    student_id = session["user_id"]

    slot = ExamSlot.query.get_or_404(slot_id)

    if slot.status != "Active":
        flash("This slot is not available.", "danger")
        return redirect(url_for("available_slots"))

    if slot.available_seats <= 0:
        flash("This slot is already full.", "danger")
        return redirect(url_for("available_slots"))

    examination = Examination.query.get_or_404(slot.exam_id)

    today = datetime.now().date()

    if today < examination.slot_booking_start_date or \
    today > examination.slot_booking_end_date:

        flash("Booking is not open for this examination.","danger")
        return redirect(url_for("available_slots"))

    existing_booking = Booking.query.filter_by(
        student_id=student_id,
        slot_id=slot_id).first()

    if existing_booking:
        flash("You have already booked this slot.","warning")
        return redirect(url_for("available_slots"))

    if request.method == "POST":

        new_booking = Booking(
            student_id=student_id,
            slot_id=slot_id,
            booking_date=datetime.now(),
            status="Booked"
        )

        slot.available_seats -= 1

        db.session.add(new_booking)
        db.session.commit()

        flash("Exam slot booked successfully.","success")
        return redirect(url_for("student_bookings"))

    return render_template(
        "student/book_slot.html",
        slot=slot)


@app.route("/student/student_profile", methods=["GET", "POST"])
@login_required
@role_required("student")
def student_profile():

    student = User.query.get_or_404(session["user_id"])

    if request.method == "POST":

        username = request.form.get("username")
        email = request.form.get("email")
        contact = request.form.get("contact")
        department = request.form.get("department")

        # Check username belongs to another user
        existing_username = User.query.filter(
            User.username == username,
            User.id != student.id).first()

        if existing_username:
            flash("This username is already taken.","danger")
            return redirect(url_for("student_profile"))

        # Check email belongs to another user
        existing_email = User.query.filter(
            User.email == email,
            User.id != student.id).first()

        if existing_email:
            flash("This email is already registered.","danger")
            return redirect(url_for("student_profile"))

        student.username = username
        student.email = email
        student.contact = contact
        student.department = department

        session["username"] = student.username

        db.session.commit()

        flash("Profile updated successfully.","success")
        return redirect(url_for("student_profile"))

    return render_template("student/student_profile.html",student=student)

@app.route("/student/student_bookings")
@login_required
@role_required("student")
def student_bookings():
    
    student_id = session["user_id"]
    bookings = Booking.query.filter_by(student_id=student_id).order_by(Booking.booking_date.desc()).all()

    return render_template("student/student_bookings.html",bookings=bookings)

@app.route("/student/cancel_bookings/cancel/<int:booking_id>")
@login_required
@role_required("student")
def cancel_bookings(booking_id):

    student_id = session["user_id"]

    booking = Booking.query.get_or_404(booking_id)

    # Check ownership
    if booking.student_id != student_id:
        flash("You are not authorized to cancel this booking.","danger")
        return redirect(url_for("student_bookings"))

    # Check booking status
    if booking.status != "Booked":
        flash("This booking cannot be cancelled.","warning")
        return redirect(url_for("student_bookings"))

    # Get examination
    examination = booking.slot.exam

    # Current date
    today = datetime.now().date()

    # Check cancellation deadline
    if today > examination.slot_booking_end_date:
        flash("Cancellation deadline has passed.","danger")
        return redirect(url_for("student_bookings"))

    # Cancel booking
    booking.status = "Cancelled"

    # Return the seat
    booking.slot.available_seats += 1

    db.session.commit()

    flash("Booking cancelled successfully.","success")
    return redirect(url_for("student_bookings"))

@app.route("/student/results")
@login_required
@role_required("student")
def student_results():

    student_id = session["user_id"]

    evaluations = (
        Evaluation.query
        .join(Booking)
        .filter(Booking.student_id == student_id)
        .order_by(Evaluation.evaluation_date.desc())
        .all())

    return render_template("student/results.html",evaluations=evaluations)

@app.route("/student/examination_history")
@login_required
@role_required("student")
def student_examination_history():

    student_id = session["user_id"]
    history = (
        Booking.query
        .filter_by(student_id=student_id)
        .order_by(Booking.booking_date.desc())
        .all())
    
    return render_template("student/examination_history.html",history=history)

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))

@app.route("/create-admin")
def create_admin():
    hashed_password = generate_password_hash("admin123")

    admin = User(
        username="admin",
        email="admin@gmail.com",
        password=hashed_password,
        role="admin",
        status="Active"
    )

    db.session.add(admin)
    db.session.commit()

    return "Admin created successfully!"


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
