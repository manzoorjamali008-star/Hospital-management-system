# 🏥 MediCore Hospital Management System

A modern, full-featured Hospital Management System built with **Django** + **Bootstrap 5**.

---

## 🚀 Quick Start

```bash
# Step 1: Navigate to project directory
cd hospital_management

# Step 2: Run the setup script (installs Django, runs migrations, creates sample data)
bash setup_and_run.sh

# Step 3: Open browser
# http://127.0.0.1:8000
# Login: admin / admin123
```

---

## ✨ Features

### Phase 1 – Core System
- ✅ **Admin Login / Logout** with secure authentication
- ✅ **Modern Dashboard** with live stats, charts, quick actions
- ✅ **Doctor Management** – Add, edit, view, delete doctors
- ✅ **Patient Management** – Full patient profiles with unique Patient ID (PID-XXXXX)
- ✅ **OPD Records** – Complete outpatient records with vitals tracking
- ✅ **Treatment / Medicine** – Multiple medicines per OPD with dosage & fees
- ✅ **Appointment Scheduling** – Calendar-style appointment management
- ✅ **Invoice & Billing** – Auto-generated invoices with print support
- ✅ **Reports & Analytics** – Charts for revenue, patient trends, doctor performance

### Advanced Features
- 🔍 **Smart Search & Filters** on every list page
- 📊 **Interactive Charts** (Chart.js) – OPD trends, patient demographics, revenue
- 🖨️ **Printable Invoices** – Clean print-ready invoice templates
- 🩺 **Vitals Tracking** – BP, Temperature, Pulse, Weight per OPD
- 👤 **Patient History** – Full visit history, invoices, appointments per patient
- 💊 **Medicine Management** – Dosage, quantity, duration, special instructions
- 🏆 **Doctor Performance** – Patient count and revenue per doctor
- 📱 **Responsive Design** – Works on mobile, tablet, desktop
- 🎨 **Modern UI** – Dark sidebar, card-based layout, status badges

---

## 📁 Project Structure

```
hospital_management/
├── manage.py
├── requirements.txt
├── setup_and_run.sh          ← Run this!
├── hospital_project/
│   ├── settings.py
│   └── urls.py
└── hospital/
    ├── models.py             ← Doctor, Patient, OPDRecord, Treatment, Appointment, Invoice
    ├── views.py              ← All views
    ├── forms.py              ← All forms
    ├── urls.py               ← URL routing
    ├── admin.py              ← Django admin config
    └── templates/hospital/
        ├── base.html         ← Sidebar layout
        ├── login.html
        ├── dashboard.html
        ├── doctor_list/detail/form
        ├── patient_list/detail/form
        ├── opd_list/detail/form
        ├── appointment_list/form
        ├── invoice_list/detail/print
        └── reports.html
```

---

## 🗄️ Database Models

| Model | Fields |
|-------|--------|
| **Doctor** | name, specialization, phone, email, fee, experience, qualification, status |
| **Patient** | patient_id (auto), name, age, gender, phone, blood_group, allergies, medical_history |
| **OPDRecord** | patient→, doctor→, date, symptoms, diagnosis, vitals (BP/Temp/Pulse/Weight), status |
| **Treatment** | opd_record→, medicine_name, dosage, quantity, duration, fee |
| **Appointment** | patient→, doctor→, date, time, reason, status |
| **Invoice** | opd_record→, consultation_fee, medicine_fee, discount, paid_amount, payment_method |

---

## 🔐 Default Credentials
- **Username:** admin
- **Password:** admin123

---

## 🛠️ Tech Stack
- **Backend:** Django 4.2+
- **Database:** SQLite (can switch to PostgreSQL)
- **Frontend:** Bootstrap 5.3, Chart.js 4.4, Font Awesome 6.5
- **Fonts:** Plus Jakarta Sans, JetBrains Mono
