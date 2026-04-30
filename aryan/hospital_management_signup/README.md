# 🏥 MediCore — Hospital Management System

A full-featured Hospital Management System built with **FastAPI + SQLite + Jinja2**.

---

## 📁 Project Structure

```
hospital_management/
├── main.py              ← FastAPI app + dashboard + startup seeding
├── database.py          ← SQLite DB setup
├── models.py            ← SQLAlchemy ORM models
├── requirements.txt     ← Python dependencies
├── routers/
│   ├── patients.py      ← Patient CRUD
│   ├── doctors.py       ← Doctor CRUD
│   ├── appointments.py  ← Appointment management
│   └── billing.py       ← Billing & invoices
└── templates/
    ├── base.html         ← Sidebar layout
    ├── dashboard.html    ← Home dashboard
    ├── patients.html     ← Patient list + search
    ├── add_patient.html  ← Add patient form
    ├── patient_detail.html
    ├── doctors.html      ← Doctor grid
    ├── add_doctor.html
    ├── appointments.html
    ├── add_appointment.html
    ├── billing.html
    ├── add_bill.html
    └── bill_detail.html  ← Printable invoice
```

---

## 🚀 How to Run

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Start the Server
```bash
python -m uvicorn main:app --reload
```

### Step 3: Open in Browser
```
http://127.0.0.1:8000
```

---

## ✅ Features

| Module       | Features                                              |
|--------------|-------------------------------------------------------|
| Dashboard    | Stats, recent patients, recent appointments           |
| Patients     | Register, search, view profile, delete                |
| Doctors      | Card grid, add by specialization, fee management      |
| Appointments | Book, update status (Scheduled/Completed/Cancelled)   |
| Billing      | Generate invoice, real-time total calculation, print  |

---

## 🗄️ Database Tables

- **patients** — id, patient_id, name, age, gender, phone, blood_group, medical_history
- **doctors** — id, doctor_id, name, specialization, qualification, consultation_fee
- **appointments** — patient_id (FK), doctor_id (FK), date, time, status, reason
- **bills** — patient_id (FK), consultation/medicine/lab/room charges, total, status

---

## 🎓 Viva Points

> "This system uses a relational database with foreign key relationships between patients, doctors, appointments and bills."

> "FastAPI provides automatic API documentation at `/docs` — RESTful endpoints with type validation."

> "The system uses SQLAlchemy ORM which abstracts SQL queries and prevents SQL injection."

> "Jinja2 templates allow server-side rendering with dynamic data."

---

## 📖 API Docs (Bonus!)
FastAPI auto-generates docs at:
```
http://127.0.0.1:8000/docs
```
