from fastapi import APIRouter, Depends, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from database import get_db
import models

router = APIRouter(prefix="/patients", tags=["patients"])
templates = Jinja2Templates(directory="templates")

def generate_patient_id(db: Session):
    count = db.query(models.Patient).count()
    return f"PAT{str(count + 1).zfill(4)}"

@router.get("/", response_class=HTMLResponse)
def patients_list(request: Request, db: Session = Depends(get_db), search: str = ""):
    query = db.query(models.Patient)
    if search:
        query = query.filter(
            models.Patient.name.contains(search) |
            models.Patient.patient_id.contains(search) |
            models.Patient.phone.contains(search)
        )
    patients = query.order_by(models.Patient.id.desc()).all()
    return templates.TemplateResponse("patients.html", {
        "request": request, "patients": patients, "search": search
    })

@router.get("/add", response_class=HTMLResponse)
def add_patient_form(request: Request):
    return templates.TemplateResponse("add_patient.html", {"request": request})

@router.post("/add")
def add_patient(
    request: Request,
    name: str = Form(...),
    age: int = Form(...),
    gender: str = Form(...),
    phone: str = Form(...),
    email: str = Form(""),
    address: str = Form(""),
    blood_group: str = Form(""),
    medical_history: str = Form(""),
    db: Session = Depends(get_db)
):
    patient_id = generate_patient_id(db)
    patient = models.Patient(
        patient_id=patient_id,
        name=name, age=age, gender=gender,
        phone=phone, email=email, address=address,
        blood_group=blood_group, medical_history=medical_history
    )
    db.add(patient)
    db.commit()
    return RedirectResponse(url="/patients/", status_code=302)

@router.get("/{patient_id}", response_class=HTMLResponse)
def patient_detail(patient_id: int, request: Request, db: Session = Depends(get_db)):
    patient = db.query(models.Patient).filter(models.Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    appointments = db.query(models.Appointment).filter(models.Appointment.patient_id == patient_id).all()
    bills = db.query(models.Bill).filter(models.Bill.patient_id == patient_id).all()
    return templates.TemplateResponse("patient_detail.html", {
        "request": request, "patient": patient, "appointments": appointments, "bills": bills
    })

@router.post("/{patient_id}/delete")
def delete_patient(patient_id: int, db: Session = Depends(get_db)):
    patient = db.query(models.Patient).filter(models.Patient.id == patient_id).first()
    if patient:
        db.delete(patient)
        db.commit()
    return RedirectResponse(url="/patients/", status_code=302)

# Also importing Appointment here for detail view
from models import Appointment, Bill
