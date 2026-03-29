from django.contrib import admin
from .models import Doctor, Patient, OPDRecord, Treatment, Appointment, Invoice


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ['name', 'specialization', 'phone', 'fee', 'status', 'experience_years']
    list_filter = ['specialization', 'status']
    search_fields = ['name', 'phone', 'email']


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ['patient_id', 'name', 'age', 'gender', 'phone', 'blood_group', 'created_at']
    list_filter = ['gender', 'blood_group']
    search_fields = ['name', 'patient_id', 'phone']


@admin.register(OPDRecord)
class OPDRecordAdmin(admin.ModelAdmin):
    list_display = ['id', 'patient', 'doctor', 'date', 'status']
    list_filter = ['status', 'date', 'doctor']
    search_fields = ['patient__name', 'doctor__name']


@admin.register(Treatment)
class TreatmentAdmin(admin.ModelAdmin):
    list_display = ['medicine_name', 'opd_record', 'quantity', 'fee', 'date']
    search_fields = ['medicine_name', 'opd_record__patient__name']


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['patient', 'doctor', 'date', 'time', 'status']
    list_filter = ['status', 'date']
    search_fields = ['patient__name', 'doctor__name']


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'opd_record', 'total_amount', 'paid_amount', 'status']
    list_filter = ['status', 'payment_method']
    search_fields = ['invoice_number', 'opd_record__patient__name']
