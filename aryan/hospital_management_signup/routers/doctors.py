from fastapi import APIRouter, Depends, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from database import get_db
import models

router = APIRouter(prefix="/doctors", tags=["doctors"])
templates = Jinja2Templates(directory="templates")

def generate_doctor_id(db: Session):
    count = db.query(models.Doctor).count()
    return f"DOC{str(count + 1).zfill(4)}"

@router.get("/", response_class=HTMLResponse)
def doctors_list(request: Request, db: Session = Depends(get_db), search: str = ""):
    query = db.query(models.Doctor)
    if search:
        query = query.filter(
            models.Doctor.name.contains(search) |
            models.Doctor.specialization.contains(search)
        )
    doctors = query.order_by(models.Doctor.id.desc()).all()
    return templates.TemplateResponse("doctors.html", {
        "request": request, "doctors": doctors, "search": search
    })

@router.get("/add", response_class=HTMLResponse)
def add_doctor_form(request: Request):
    return templates.TemplateResponse("add_doctor.html", {"request": request})

@router.post("/add")
def add_doctor(
    request: Request,
    name: str = Form(...),
    specialization: str = Form(...),
    phone: str = Form(...),
    email: str = Form(""),
    qualification: str = Form(""),
    experience_years: int = Form(0),
    available_days: str = Form(""),
    consultation_fee: float = Form(500.0),
    db: Session = Depends(get_db)
):
    doctor_id = generate_doctor_id(db)
    doctor = models.Doctor(
        doctor_id=doctor_id,
        name=name, specialization=specialization,
        phone=phone, email=email, qualification=qualification,
        experience_years=experience_years,
        available_days=available_days,
        consultation_fee=consultation_fee
    )
    db.add(doctor)
    db.commit()
    return RedirectResponse(url="/doctors/", status_code=302)

@router.post("/{doctor_id}/delete")
def delete_doctor(doctor_id: int, db: Session = Depends(get_db)):
    doctor = db.query(models.Doctor).filter(models.Doctor.id == doctor_id).first()
    if doctor:
        db.delete(doctor)
        db.commit()
    return RedirectResponse(url="/doctors/", status_code=302)
