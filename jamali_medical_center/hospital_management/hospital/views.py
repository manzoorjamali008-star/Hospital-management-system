from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Sum, Q
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from datetime import date, timedelta
from .models import Doctor, Patient, OPDRecord, Treatment, Appointment, Invoice
from .forms import (LoginForm, DoctorForm, PatientForm, OPDRecordForm,
                    TreatmentForm, AppointmentForm, InvoiceForm)
import json


# ──────────────────────────────────────────────
# AUTH VIEWS
# ──────────────────────────────────────────────

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'hospital/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')


# ──────────────────────────────────────────────
# DASHBOARD
# ──────────────────────────────────────────────

@login_required
def dashboard(request):
    today = date.today()
    this_month_start = today.replace(day=1)

    stats = {
        'total_doctors': Doctor.objects.filter(status='Active').count(),
        'total_patients': Patient.objects.count(),
        'today_opd': OPDRecord.objects.filter(date=today).count(),
        'today_appointments': Appointment.objects.filter(date=today).count(),
        'monthly_revenue': Invoice.objects.filter(
            created_at__date__gte=this_month_start
        ).aggregate(total=Sum('paid_amount'))['total'] or 0,
        'pending_invoices': Invoice.objects.filter(status__in=['Unpaid', 'Partial']).count(),
        'new_patients_month': Patient.objects.filter(
            created_at__date__gte=this_month_start
        ).count(),
        'follow_ups_today': OPDRecord.objects.filter(follow_up_date=today).count(),
    }

    recent_opd = OPDRecord.objects.select_related('patient', 'doctor').order_by('-created_at')[:8]
    today_appointments = Appointment.objects.filter(
        date=today
    ).select_related('patient', 'doctor').order_by('time')[:10]

    # Monthly OPD chart data (last 7 days)
    last_7_days = []
    opd_counts = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        last_7_days.append(d.strftime('%b %d'))
        opd_counts.append(OPDRecord.objects.filter(date=d).count())

    # Doctor wise patients
    top_doctors = Doctor.objects.annotate(
        patient_count=Count('opdrecord')
    ).order_by('-patient_count')[:5]

    # Recent patients
    recent_patients = Patient.objects.order_by('-created_at')[:5]

    context = {
        'stats': stats,
        'recent_opd': recent_opd,
        'today_appointments': today_appointments,
        'chart_labels': json.dumps(last_7_days),
        'chart_data': json.dumps(opd_counts),
        'top_doctors': top_doctors,
        'recent_patients': recent_patients,
    }
    return render(request, 'hospital/dashboard.html', context)


# ──────────────────────────────────────────────
# DOCTOR VIEWS
# ──────────────────────────────────────────────

@login_required
def doctor_list(request):
    query = request.GET.get('q', '')
    specialization = request.GET.get('specialization', '')
    status = request.GET.get('status', '')

    doctors = Doctor.objects.annotate(patient_count=Count('opdrecord'))
    if query:
        doctors = doctors.filter(Q(name__icontains=query) | Q(specialization__icontains=query))
    if specialization:
        doctors = doctors.filter(specialization=specialization)
    if status:
        doctors = doctors.filter(status=status)

    context = {
        'doctors': doctors,
        'query': query,
        'specializations': Doctor.SPECIALIZATION_CHOICES,
        'selected_specialization': specialization,
        'selected_status': status,
    }
    return render(request, 'hospital/doctor_list.html', context)


@login_required
def doctor_add(request):
    form = DoctorForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        doctor = form.save()
        messages.success(request, f'Dr. {doctor.name} added successfully!')
        return redirect('doctor_list')
    return render(request, 'hospital/doctor_form.html', {'form': form, 'title': 'Add Doctor'})


@login_required
def doctor_edit(request, pk):
    doctor = get_object_or_404(Doctor, pk=pk)
    form = DoctorForm(request.POST or None, request.FILES or None, instance=doctor)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f'Dr. {doctor.name} updated successfully!')
        return redirect('doctor_list')
    return render(request, 'hospital/doctor_form.html', {'form': form, 'title': 'Edit Doctor', 'doctor': doctor})


@login_required
def doctor_detail(request, pk):
    doctor = get_object_or_404(Doctor, pk=pk)
    opd_records = OPDRecord.objects.filter(doctor=doctor).select_related('patient').order_by('-date')[:10]
    context = {'doctor': doctor, 'opd_records': opd_records}
    return render(request, 'hospital/doctor_detail.html', context)


@login_required
def doctor_delete(request, pk):
    doctor = get_object_or_404(Doctor, pk=pk)
    if request.method == 'POST':
        name = doctor.name
        doctor.delete()
        messages.success(request, f'Dr. {name} deleted successfully!')
        return redirect('doctor_list')
    return render(request, 'hospital/confirm_delete.html', {'object': doctor, 'type': 'Doctor'})


# ──────────────────────────────────────────────
# PATIENT VIEWS
# ──────────────────────────────────────────────

@login_required
def patient_list(request):
    query = request.GET.get('q', '')
    gender = request.GET.get('gender', '')
    blood_group = request.GET.get('blood_group', '')

    patients = Patient.objects.all()
    if query:
        patients = patients.filter(
            Q(name__icontains=query) | Q(patient_id__icontains=query) | Q(phone__icontains=query)
        )
    if gender:
        patients = patients.filter(gender=gender)
    if blood_group:
        patients = patients.filter(blood_group=blood_group)

    context = {
        'patients': patients,
        'query': query,
        'selected_gender': gender,
        'selected_blood_group': blood_group,
        'blood_groups': Patient.BLOOD_GROUP_CHOICES,
    }
    return render(request, 'hospital/patient_list.html', context)


@login_required
def patient_add(request):
    form = PatientForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        patient = form.save()
        messages.success(request, f'Patient {patient.name} (ID: {patient.patient_id}) added successfully!')
        return redirect('patient_list')
    return render(request, 'hospital/patient_form.html', {'form': form, 'title': 'Add Patient'})


@login_required
def patient_edit(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    form = PatientForm(request.POST or None, request.FILES or None, instance=patient)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f'Patient {patient.name} updated successfully!')
        return redirect('patient_list')
    return render(request, 'hospital/patient_form.html', {'form': form, 'title': 'Edit Patient', 'patient': patient})


@login_required
def patient_detail(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    opd_records = OPDRecord.objects.filter(patient=patient).select_related('doctor').order_by('-date')
    appointments = Appointment.objects.filter(patient=patient).select_related('doctor').order_by('-date')
    invoices = Invoice.objects.filter(opd_record__patient=patient).order_by('-created_at')
    context = {
        'patient': patient,
        'opd_records': opd_records,
        'appointments': appointments,
        'invoices': invoices,
    }
    return render(request, 'hospital/patient_detail.html', context)


@login_required
def patient_delete(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        name = patient.name
        patient.delete()
        messages.success(request, f'Patient {name} deleted successfully!')
        return redirect('patient_list')
    return render(request, 'hospital/confirm_delete.html', {'object': patient, 'type': 'Patient'})


# ──────────────────────────────────────────────
# OPD VIEWS
# ──────────────────────────────────────────────

@login_required
def opd_list(request):
    query = request.GET.get('q', '')
    status = request.GET.get('status', '')
    date_filter = request.GET.get('date', '')

    records = OPDRecord.objects.select_related('patient', 'doctor').all()
    if query:
        records = records.filter(
            Q(patient__name__icontains=query) | Q(doctor__name__icontains=query)
        )
    if status:
        records = records.filter(status=status)
    if date_filter:
        records = records.filter(date=date_filter)

    context = {
        'records': records,
        'query': query,
        'selected_status': status,
        'date_filter': date_filter,
        'status_choices': OPDRecord.STATUS_CHOICES,
    }
    return render(request, 'hospital/opd_list.html', context)


@login_required
def opd_add(request):
    form = OPDRecordForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        opd = form.save()
        messages.success(request, f'OPD Record created for {opd.patient.name}!')
        return redirect('opd_detail', pk=opd.pk)
    return render(request, 'hospital/opd_form.html', {'form': form, 'title': 'New OPD Record'})


@login_required
def opd_edit(request, pk):
    opd = get_object_or_404(OPDRecord, pk=pk)
    form = OPDRecordForm(request.POST or None, instance=opd)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'OPD Record updated successfully!')
        return redirect('opd_detail', pk=opd.pk)
    return render(request, 'hospital/opd_form.html', {'form': form, 'title': 'Edit OPD Record', 'opd': opd})


@login_required
def opd_detail(request, pk):
    opd = get_object_or_404(OPDRecord, pk=pk)
    treatments = Treatment.objects.filter(opd_record=opd)
    treatment_form = TreatmentForm()
    invoice = Invoice.objects.filter(opd_record=opd).first()
    context = {
        'opd': opd,
        'treatments': treatments,
        'treatment_form': treatment_form,
        'invoice': invoice,
    }
    return render(request, 'hospital/opd_detail.html', context)


@login_required
def opd_delete(request, pk):
    opd = get_object_or_404(OPDRecord, pk=pk)
    if request.method == 'POST':
        opd.delete()
        messages.success(request, 'OPD Record deleted successfully!')
        return redirect('opd_list')
    return render(request, 'hospital/confirm_delete.html', {'object': opd, 'type': 'OPD Record'})


# ──────────────────────────────────────────────
# TREATMENT VIEWS
# ──────────────────────────────────────────────

@login_required
def treatment_add(request, opd_pk):
    opd = get_object_or_404(OPDRecord, pk=opd_pk)
    form = TreatmentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        treatment = form.save(commit=False)
        treatment.opd_record = opd
        treatment.save()
        messages.success(request, f'Treatment "{treatment.medicine_name}" added!')
        return redirect('opd_detail', pk=opd.pk)
    return render(request, 'hospital/treatment_form.html', {'form': form, 'opd': opd})


@login_required
def treatment_delete(request, pk):
    treatment = get_object_or_404(Treatment, pk=pk)
    opd_pk = treatment.opd_record.pk
    if request.method == 'POST':
        treatment.delete()
        messages.success(request, 'Treatment removed!')
    return redirect('opd_detail', pk=opd_pk)


# ──────────────────────────────────────────────
# APPOINTMENT VIEWS
# ──────────────────────────────────────────────

@login_required
def appointment_list(request):
    query = request.GET.get('q', '')
    status = request.GET.get('status', '')
    date_filter = request.GET.get('date', '')

    appointments = Appointment.objects.select_related('patient', 'doctor').all()
    if query:
        appointments = appointments.filter(
            Q(patient__name__icontains=query) | Q(doctor__name__icontains=query)
        )
    if status:
        appointments = appointments.filter(status=status)
    if date_filter:
        appointments = appointments.filter(date=date_filter)

    context = {
        'appointments': appointments,
        'query': query,
        'selected_status': status,
        'date_filter': date_filter,
        'status_choices': Appointment.STATUS_CHOICES,
    }
    return render(request, 'hospital/appointment_list.html', context)


@login_required
def appointment_add(request):
    form = AppointmentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        apt = form.save()
        messages.success(request, f'Appointment scheduled for {apt.patient.name}!')
        return redirect('appointment_list')
    return render(request, 'hospital/appointment_form.html', {'form': form, 'title': 'Schedule Appointment'})


@login_required
def appointment_edit(request, pk):
    apt = get_object_or_404(Appointment, pk=pk)
    form = AppointmentForm(request.POST or None, instance=apt)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Appointment updated successfully!')
        return redirect('appointment_list')
    return render(request, 'hospital/appointment_form.html', {'form': form, 'title': 'Edit Appointment', 'apt': apt})


@login_required
def appointment_delete(request, pk):
    apt = get_object_or_404(Appointment, pk=pk)
    if request.method == 'POST':
        apt.delete()
        messages.success(request, 'Appointment cancelled!')
        return redirect('appointment_list')
    return render(request, 'hospital/confirm_delete.html', {'object': apt, 'type': 'Appointment'})


# ──────────────────────────────────────────────
# INVOICE VIEWS
# ──────────────────────────────────────────────

@login_required
def invoice_list(request):
    status = request.GET.get('status', '')
    invoices = Invoice.objects.select_related('opd_record__patient', 'opd_record__doctor').all()
    if status:
        invoices = invoices.filter(status=status)
    total_revenue = invoices.aggregate(total=Sum('paid_amount'))['total'] or 0
    context = {
        'invoices': invoices,
        'selected_status': status,
        'total_revenue': total_revenue,
    }
    return render(request, 'hospital/invoice_list.html', context)


@login_required
def invoice_create(request, opd_pk):
    opd = get_object_or_404(OPDRecord, pk=opd_pk)
    existing = Invoice.objects.filter(opd_record=opd).first()
    if existing:
        return redirect('invoice_detail', pk=existing.pk)

    medicine_total = sum(t.fee * t.quantity for t in opd.treatment_set.all())
    initial = {
        'consultation_fee': opd.doctor.fee,
        'medicine_fee': medicine_total,
    }
    form = InvoiceForm(request.POST or None, initial=initial)
    if request.method == 'POST' and form.is_valid():
        invoice = form.save(commit=False)
        invoice.opd_record = opd
        invoice.save()
        messages.success(request, f'Invoice {invoice.invoice_number} created!')
        return redirect('invoice_detail', pk=invoice.pk)
    return render(request, 'hospital/invoice_form.html', {'form': form, 'opd': opd})


@login_required
def invoice_detail(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    return render(request, 'hospital/invoice_detail.html', {'invoice': invoice})


@login_required
def invoice_print(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    return render(request, 'hospital/invoice_print.html', {'invoice': invoice})


# ──────────────────────────────────────────────
# REPORTS
# ──────────────────────────────────────────────

@login_required
def reports(request):
    today = date.today()
    month_start = today.replace(day=1)

    monthly_revenue = Invoice.objects.filter(
        created_at__date__gte=month_start
    ).aggregate(total=Sum('paid_amount'))['total'] or 0

    top_doctors = Doctor.objects.annotate(
        visits=Count('opdrecord'),
        revenue=Sum('opdrecord__treatment__fee')
    ).order_by('-visits')[:10]

    specialization_stats = Doctor.objects.values('specialization').annotate(
        count=Count('id'),
        visits=Count('opdrecord')
    ).order_by('-visits')

    gender_stats = Patient.objects.values('gender').annotate(count=Count('id'))

    monthly_patients = []
    monthly_labels = []
    for i in range(5, -1, -1):
        m = (today.replace(day=1) - timedelta(days=i * 30)).replace(day=1)
        count = Patient.objects.filter(
            created_at__year=m.year,
            created_at__month=m.month
        ).count()
        monthly_patients.append(count)
        monthly_labels.append(m.strftime('%b %Y'))

    context = {
        'monthly_revenue': monthly_revenue,
        'top_doctors': top_doctors,
        'specialization_stats': specialization_stats,
        'gender_stats': gender_stats,
        'monthly_patients_data': json.dumps(monthly_patients),
        'monthly_labels': json.dumps(monthly_labels),
    }
    return render(request, 'hospital/reports.html', context)


# ──────────────────────────────────────────────
# AJAX / API
# ──────────────────────────────────────────────

@login_required
def patient_search_ajax(request):
    query = request.GET.get('q', '')
    patients = Patient.objects.filter(
        Q(name__icontains=query) | Q(patient_id__icontains=query)
    ).values('id', 'name', 'patient_id', 'phone')[:10]
    return JsonResponse({'patients': list(patients)})
