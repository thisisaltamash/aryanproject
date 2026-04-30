from fastapi import APIRouter, Depends, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from database import get_db
import models

router = APIRouter(prefix="/appointments", tags=["appointments"])
templates = Jinja2Templates(directory="templates")

def generate_appointment_id(db: Session):
    count = db.query(models.Appointment).count()
    return f"APT{str(count + 1).zfill(4)}"

@router.get("/", response_class=HTMLResponse)
def appointments_list(request: Request, db: Session = Depends(get_db)):
    appointments = (
        db.query(models.Appointment)
        .order_by(models.Appointment.id.desc())
        .all()
    )
    return templates.TemplateResponse("appointments.html", {
        "request": request, "appointments": appointments
    })

@router.get("/add", response_class=HTMLResponse)
def add_appointment_form(request: Request, db: Session = Depends(get_db)):
    patients = db.query(models.Patient).all()
    doctors = db.query(models.Doctor).all()
    return templates.TemplateResponse("add_appointment.html", {
        "request": request, "patients": patients, "doctors": doctors
    })

@router.post("/add")
def add_appointment(
    patient_id: int = Form(...),
    doctor_id: int = Form(...),
    appointment_date: str = Form(...),
    appointment_time: str = Form(...),
    reason: str = Form(""),
    db: Session = Depends(get_db)
):
    apt_id = generate_appointment_id(db)
    appointment = models.Appointment(
        appointment_id=apt_id,
        patient_id=patient_id,
        doctor_id=doctor_id,
        appointment_date=appointment_date,
        appointment_time=appointment_time,
        reason=reason
    )
    db.add(appointment)
    db.commit()
    return RedirectResponse(url="/appointments/", status_code=302)

@router.post("/{apt_id}/update-status")
def update_status(apt_id: int, status: str = Form(...), notes: str = Form(""), db: Session = Depends(get_db)):
    apt = db.query(models.Appointment).filter(models.Appointment.id == apt_id).first()
    if apt:
        apt.status = status
        apt.notes = notes
        db.commit()
    return RedirectResponse(url="/appointments/", status_code=302)

@router.post("/{apt_id}/delete")
def delete_appointment(apt_id: int, db: Session = Depends(get_db)):
    apt = db.query(models.Appointment).filter(models.Appointment.id == apt_id).first()
    if apt:
        db.delete(apt)
        db.commit()
    return RedirectResponse(url="/appointments/", status_code=302)
