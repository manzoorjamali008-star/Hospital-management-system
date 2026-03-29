#!/bin/bash
# ═══════════════════════════════════════════════════════════
#  MediCore HMS - Setup Script
#  Run this script to initialize and start the project
# ═══════════════════════════════════════════════════════════

echo ""
echo "  ╔══════════════════════════════════════╗"
echo "  ║    🏥  MediCore HMS Setup Script      ║"
echo "  ╚══════════════════════════════════════╝"
echo ""

# Install Django
echo "📦 Installing Django..."
pip install django pillow --break-system-packages -q
echo "✅ Django installed"

# Run migrations
echo ""
echo "🗄️  Running database migrations..."
python manage.py makemigrations hospital
python manage.py migrate

# Create superuser and sample data
echo ""
echo "👤 Creating admin user & sample data..."
python manage.py shell << 'PYTHON_EOF'
from django.contrib.auth.models import User
from hospital.models import Doctor, Patient, OPDRecord, Treatment, Appointment

# Create admin user
if not User.objects.filter(username='admin').exists():
    user = User.objects.create_superuser('admin', 'admin@medicore.com', 'admin123')
    user.first_name = 'Super'
    user.last_name = 'Admin'
    user.save()
    print("✅ Admin user created: admin / admin123")

# Sample Doctors
doctors_data = [
    {'name': 'Ahmed Raza', 'specialization': 'Cardiology', 'phone': '0300-1234567', 'fee': 1500, 'experience_years': 12, 'qualification': 'MBBS, FCPS (Cardiology)'},
    {'name': 'Fatima Malik', 'specialization': 'Gynecology', 'phone': '0333-2345678', 'fee': 1200, 'experience_years': 8, 'qualification': 'MBBS, FCPS (Gynae)'},
    {'name': 'Hassan Ali', 'specialization': 'Pediatrics', 'phone': '0321-3456789', 'fee': 800, 'experience_years': 15, 'qualification': 'MBBS, DCH'},
    {'name': 'Ayesha Khan', 'specialization': 'Neurology', 'phone': '0312-4567890', 'fee': 2000, 'experience_years': 10, 'qualification': 'MBBS, FCPS (Neuro)'},
    {'name': 'Bilal Hussain', 'specialization': 'General', 'phone': '0345-5678901', 'fee': 500, 'experience_years': 5, 'qualification': 'MBBS'},
]

for d in doctors_data:
    Doctor.objects.get_or_create(name=d['name'], defaults=d)

print(f"✅ {len(doctors_data)} sample doctors created")

# Sample Patients
from datetime import date, timedelta
patients_data = [
    {'name': 'Muhammad Usman', 'age': 35, 'gender': 'Male', 'phone': '0300-1111111', 'address': 'DHA Phase 5, Lahore', 'blood_group': 'B+'},
    {'name': 'Sana Tariq', 'age': 28, 'gender': 'Female', 'phone': '0333-2222222', 'address': 'Gulshan-e-Iqbal, Karachi', 'blood_group': 'A+'},
    {'name': 'Zain Ahmed', 'age': 45, 'gender': 'Male', 'phone': '0321-3333333', 'address': 'F-7, Islamabad', 'blood_group': 'O+'},
    {'name': 'Hina Baig', 'age': 32, 'gender': 'Female', 'phone': '0312-4444444', 'address': 'Saddar, Rawalpindi', 'blood_group': 'AB+'},
    {'name': 'Kamran Iqbal', 'age': 55, 'gender': 'Male', 'phone': '0345-5555555', 'address': 'Cantt, Peshawar', 'blood_group': 'O-'},
]

for p in patients_data:
    Patient.objects.get_or_create(name=p['name'], defaults=p)

print(f"✅ {len(patients_data)} sample patients created")

# Sample OPD Records
doctors = list(Doctor.objects.all()[:5])
patients = list(Patient.objects.all()[:5])

if doctors and patients:
    opd_data = [
        {'patient': patients[0], 'doctor': doctors[0], 'date': date.today(), 'symptoms': 'Chest pain, shortness of breath', 'diagnosis': 'Mild angina, needs medication', 'status': 'Completed', 'bp': '130/90', 'pulse': '85 bpm'},
        {'patient': patients[1], 'doctor': doctors[1], 'date': date.today() - timedelta(days=1), 'symptoms': 'Lower back pain, fatigue', 'diagnosis': 'Prenatal checkup - Normal', 'status': 'Completed'},
        {'patient': patients[2], 'doctor': doctors[3], 'date': date.today(), 'symptoms': 'Severe headache, dizziness', 'diagnosis': 'Migraine - Prescribed medication', 'status': 'In Progress', 'bp': '140/95'},
        {'patient': patients[3], 'doctor': doctors[2], 'date': date.today() - timedelta(days=3), 'symptoms': 'Fever, cough', 'diagnosis': 'Viral infection', 'status': 'Follow Up', 'temperature': '101°F'},
        {'patient': patients[4], 'doctor': doctors[4], 'date': date.today() - timedelta(days=2), 'symptoms': 'General checkup', 'diagnosis': 'Healthy, minor vitamin deficiency', 'status': 'Completed'},
    ]
    
    for od in opd_data:
        opd = OPDRecord.objects.create(**od)
        Treatment.objects.create(
            opd_record=opd,
            medicine_name='Paracetamol',
            dosage='500mg twice daily',
            quantity=20,
            duration_days=7,
            fee=150,
            date=od['date']
        )

    print("✅ Sample OPD records & treatments created")

    # Sample Appointments
    for i, p in enumerate(patients[:3]):
        Appointment.objects.get_or_create(
            patient=p,
            doctor=doctors[i % len(doctors)],
            date=date.today() + timedelta(days=i+1),
            time='10:00',
            defaults={'reason': 'Follow-up consultation', 'status': 'Scheduled'}
        )
    print("✅ Sample appointments created")

print("")
print("  ════════════════════════════════════")
print("  🎉 Setup Complete!")
print("  ════════════════════════════════════")
print("  Username: admin")
print("  Password: admin123")
print("  ════════════════════════════════════")
PYTHON_EOF

echo ""
echo "🚀 Starting Django development server..."
echo ""
echo "  ┌──────────────────────────────────────┐"
echo "  │  Open:  http://127.0.0.1:8000        │"
echo "  │  Login: admin / admin123             │"
echo "  └──────────────────────────────────────┘"
echo ""

python manage.py runserver 0.0.0.0:8000
