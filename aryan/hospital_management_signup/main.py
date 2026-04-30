from fastapi import FastAPI, Request, Depends, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from database import engine, get_db
import models
from routers import patients, doctors, appointments, billing
from auth import (
    get_current_user, create_session_token,
    verify_password, hash_password, COOKIE_NAME, seed_users
)
import re

models.Base.metadata.create_all(bind=engine)

def is_valid_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

app = FastAPI(title="Hospital Management System", version="1.0.0")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

app.include_router(patients.router)
app.include_router(doctors.router)
app.include_router(appointments.router)
app.include_router(billing.router)

# ─────────────────────────────────────────
#  MIDDLEWARE — protect all routes
# ─────────────────────────────────────────
PUBLIC_PATHS = {"/login", "/register"}

@app.middleware("http")
async def auth_middleware(request: Request, call_next):
    path = request.url.path
    if path in PUBLIC_PATHS or path.startswith("/static"):
        return await call_next(request)
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    return await call_next(request)


# ─────────────────────────────────────────
#  REGISTER
# ─────────────────────────────────────────
@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request, db: Session = Depends(get_db)):
    # Already logged in → dashboard
    if get_current_user(request):
        return RedirectResponse(url="/", status_code=302)
    return templates.TemplateResponse("register.html", {
        "request": request, "error": None, "success": None, "form": {}
    })

@app.post("/register", response_class=HTMLResponse)
def register_submit(
    request: Request,
    first_name: str = Form(...),
    last_name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(""),
    username: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    terms: str = Form(None),
    db: Session = Depends(get_db)
):
    form_data = {
        "first_name": first_name, "last_name": last_name,
        "email": email, "phone": phone, "username": username
    }

    # Validation
    if email and not is_valid_email(email):
        return templates.TemplateResponse("register.html", {
            "request": request,
            "error": "Please enter a valid email address.",
            "success": None, "form": form_data
        })
    if password != confirm_password:
        return templates.TemplateResponse("register.html", {
            "request": request,
            "error": "Passwords do not match. Please try again.",
            "success": None, "form": form_data
        })
    if len(password) < 6:
        return templates.TemplateResponse("register.html", {
            "request": request,
            "error": "Password must be at least 6 characters.",
            "success": None, "form": form_data
        })
    if not terms:
        return templates.TemplateResponse("register.html", {
            "request": request,
            "error": "You must agree to the terms & conditions.",
            "success": None, "form": form_data
        })

    # Check username already exists
    existing = db.query(models.User).filter(models.User.username == username).first()
    if existing:
        return templates.TemplateResponse("register.html", {
            "request": request,
            "error": f"Username '{username}' is already taken. Choose another.",
            "success": None, "form": form_data
        })

    # Create user
    user = models.User(
        first_name=first_name,
        last_name=last_name,
        email=email,
        phone=phone,
        username=username,
        password_hash=hash_password(password),
        role="admin"
    )
    db.add(user)
    db.commit()

    # Redirect to login with success message in URL
    return RedirectResponse(url="/login?registered=1", status_code=302)


# ─────────────────────────────────────────
#  LOGIN / LOGOUT
# ─────────────────────────────────────────
@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request, registered: str = None):
    if get_current_user(request):
        return RedirectResponse(url="/", status_code=302)
    success_msg = "Account created successfully! Please sign in." if registered else None
    return templates.TemplateResponse("login.html", {
        "request": request, "error": None, "success": success_msg
    })

@app.post("/login")
def login_submit(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = db.query(models.User).filter(models.User.username == username).first()
    if not user or not verify_password(password, user.password_hash):
        return templates.TemplateResponse("login.html", {
            "request": request,
            "error": "Invalid username or password. Please try again.",
            "success": None, "username": username
        })
    token = create_session_token(user.id, user.username, user.role)
    response = RedirectResponse(url="/", status_code=302)
    response.set_cookie(key=COOKIE_NAME, value=token, httponly=True, max_age=86400, samesite="lax")
    return response

@app.get("/logout")
def logout():
    response = RedirectResponse(url="/login", status_code=302)
    response.delete_cookie(COOKIE_NAME)
    return response


# ─────────────────────────────────────────
#  DASHBOARD
# ─────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    current_user = get_current_user(request)
    total_patients = db.query(models.Patient).count()
    total_doctors = db.query(models.Doctor).count()
    total_appointments = db.query(models.Appointment).count()
    total_bills = db.query(models.Bill).count()
    scheduled = db.query(models.Appointment).filter(models.Appointment.status == "Scheduled").count()
    completed = db.query(models.Appointment).filter(models.Appointment.status == "Completed").count()
    pending_bills = db.query(models.Bill).filter(models.Bill.status == "Pending").count()
    paid_bills = db.query(models.Bill).filter(models.Bill.status == "Paid").count()
    from sqlalchemy import func
    total_revenue = db.query(func.sum(models.Bill.paid_amount)).scalar() or 0
    pending_revenue = db.query(func.sum(models.Bill.total_amount - models.Bill.paid_amount)).scalar() or 0
    recent_patients = db.query(models.Patient).order_by(models.Patient.id.desc()).limit(5).all()
    recent_appointments = db.query(models.Appointment).order_by(models.Appointment.id.desc()).limit(5).all()
    return templates.TemplateResponse("dashboard.html", {
        "request": request, "current_user": current_user,
        "total_patients": total_patients, "total_doctors": total_doctors,
        "total_appointments": total_appointments, "total_bills": total_bills,
        "scheduled": scheduled, "completed": completed,
        "pending_bills": pending_bills, "paid_bills": paid_bills,
        "total_revenue": round(total_revenue, 2),
        "pending_revenue": round(pending_revenue, 2),
        "recent_patients": recent_patients, "recent_appointments": recent_appointments,
    })


# ─────────────────────────────────────────
#  STARTUP — seed demo data only
# ─────────────────────────────────────────
@app.on_event("startup")
def seed_data():
    db = next(get_db())
    # Note: Users ko seed nahi karte — pehle register karna padega
    if db.query(models.Doctor).count() == 0:
        db.add_all([
            models.Doctor(doctor_id="DOC0001", name="Dr. Anil Sharma", specialization="Cardiology",
                         phone="9876543210", qualification="MBBS, MD", experience_years=15,
                         available_days="Mon,Tue,Wed,Thu,Fri", consultation_fee=800),
            models.Doctor(doctor_id="DOC0002", name="Dr. Priya Mehta", specialization="Neurology",
                         phone="9876543211", qualification="MBBS, DM", experience_years=10,
                         available_days="Mon,Wed,Fri", consultation_fee=1000),
            models.Doctor(doctor_id="DOC0003", name="Dr. Rahul Verma", specialization="Orthopedics",
                         phone="9876543212", qualification="MBBS, MS", experience_years=12,
                         available_days="Tue,Thu,Sat", consultation_fee=700),
        ])
        db.commit()
    if db.query(models.Patient).count() == 0:
        db.add_all([
            models.Patient(patient_id="PAT0001", name="Ramesh Kumar", age=45, gender="Male",
                          phone="9123456789", blood_group="O+", address="Delhi"),
            models.Patient(patient_id="PAT0002", name="Sunita Devi", age=32, gender="Female",
                          phone="9123456790", blood_group="A+", address="Mumbai"),
            models.Patient(patient_id="PAT0003", name="Arjun Singh", age=28, gender="Male",
                          phone="9123456791", blood_group="B+", address="Pune"),
        ])
        db.commit()
