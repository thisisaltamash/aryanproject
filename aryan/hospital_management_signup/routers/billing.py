from fastapi import APIRouter, Depends, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from database import get_db
import models

router = APIRouter(prefix="/billing", tags=["billing"])
templates = Jinja2Templates(directory="templates")

def generate_bill_id(db: Session):
    count = db.query(models.Bill).count()
    return f"BILL{str(count + 1).zfill(4)}"

@router.get("/", response_class=HTMLResponse)
def billing_list(request: Request, db: Session = Depends(get_db)):
    bills = db.query(models.Bill).order_by(models.Bill.id.desc()).all()
    return templates.TemplateResponse("billing.html", {
        "request": request, "bills": bills
    })

@router.get("/add", response_class=HTMLResponse)
def add_bill_form(request: Request, db: Session = Depends(get_db)):
    patients = db.query(models.Patient).all()
    return templates.TemplateResponse("add_bill.html", {
        "request": request, "patients": patients
    })

@router.post("/add")
def add_bill(
    patient_id: int = Form(...),
    consultation_fee: float = Form(0),
    medicine_charges: float = Form(0),
    lab_charges: float = Form(0),
    room_charges: float = Form(0),
    other_charges: float = Form(0),
    paid_amount: float = Form(0),
    notes: str = Form(""),
    db: Session = Depends(get_db)
):
    # Verify patient exists
    patient = db.query(models.Patient).filter(models.Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    total = consultation_fee + medicine_charges + lab_charges + room_charges + other_charges
    if paid_amount >= total:
        status = "Paid"
    elif paid_amount > 0:
        status = "Partial"
    else:
        status = "Pending"

    bill = models.Bill(
        bill_id=generate_bill_id(db),
        patient_id=patient_id,
        consultation_fee=consultation_fee,
        medicine_charges=medicine_charges,
        lab_charges=lab_charges,
        room_charges=room_charges,
        other_charges=other_charges,
        total_amount=total,
        paid_amount=paid_amount,
        status=status,
        notes=notes
    )
    db.add(bill)
    db.commit()
    return RedirectResponse(url="/billing/", status_code=302)

@router.get("/{bill_id}/view", response_class=HTMLResponse)
def view_bill(bill_id: int, request: Request, db: Session = Depends(get_db)):
    bill = db.query(models.Bill).filter(models.Bill.id == bill_id).first()
    return templates.TemplateResponse("bill_detail.html", {
        "request": request, "bill": bill
    })

@router.post("/{bill_id}/delete")
def delete_bill(bill_id: int, db: Session = Depends(get_db)):
    bill = db.query(models.Bill).filter(models.Bill.id == bill_id).first()
    if bill:
        db.delete(bill)
        db.commit()
    return RedirectResponse(url="/billing/", status_code=302)
