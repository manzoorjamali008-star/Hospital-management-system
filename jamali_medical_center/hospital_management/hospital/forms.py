from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import Doctor, Patient, OPDRecord, Treatment, Appointment, Invoice


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username',
            'id': 'username'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password',
            'id': 'password'
        })
    )


class DoctorForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ['name', 'specialization', 'phone', 'email', 'fee', 'experience_years',
                  'qualification', 'status', 'available_days', 'address', 'profile_image']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Doctor Full Name'}),
            'specialization': forms.Select(attrs={'class': 'form-select'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+92-XXX-XXXXXXX'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'doctor@hospital.com'}),
            'fee': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Consultation fee'}),
            'experience_years': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Years of experience'}),
            'qualification': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. MBBS, FCPS'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'available_days': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Mon-Sat'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'profile_image': forms.FileInput(attrs={'class': 'form-control'}),
        }


class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['name', 'age', 'gender', 'phone', 'email', 'address', 'blood_group',
                  'emergency_contact', 'emergency_contact_name', 'allergies', 'medical_history', 'profile_image']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Patient Full Name'}),
            'age': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Age in years'}),
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+92-XXX-XXXXXXX'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'patient@email.com'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'blood_group': forms.Select(attrs={'class': 'form-select'}),
            'emergency_contact': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Emergency contact number'}),
            'emergency_contact_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Emergency contact name'}),
            'allergies': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Known allergies...'}),
            'medical_history': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Previous medical conditions...'}),
            'profile_image': forms.FileInput(attrs={'class': 'form-control'}),
        }


class OPDRecordForm(forms.ModelForm):
    class Meta:
        model = OPDRecord
        fields = ['patient', 'doctor', 'date', 'time', 'symptoms', 'diagnosis',
                  'notes', 'status', 'follow_up_date', 'bp', 'temperature', 'pulse', 'weight']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-select select2'}),
            'doctor': forms.Select(attrs={'class': 'form-select select2'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'symptoms': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Describe symptoms...'}),
            'diagnosis': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Diagnosis details...'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Additional notes...'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'follow_up_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'bp': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '120/80'}),
            'temperature': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '98.6°F'}),
            'pulse': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '72 bpm'}),
            'weight': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '70 kg'}),
        }


class TreatmentForm(forms.ModelForm):
    class Meta:
        model = Treatment
        fields = ['medicine_name', 'dosage', 'quantity', 'duration_days', 'instructions', 'fee', 'date']
        widgets = {
            'medicine_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Medicine name'}),
            'dosage': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 500mg twice daily'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'duration_days': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'instructions': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Special instructions...'}),
            'fee': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Medicine fee (PKR)'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['patient', 'doctor', 'date', 'time', 'reason', 'status', 'notes']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-select select2'}),
            'doctor': forms.Select(attrs={'class': 'form-select select2'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Reason for appointment...'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }


class InvoiceForm(forms.ModelForm):
    class Meta:
        model = Invoice
        fields = ['consultation_fee', 'medicine_fee', 'other_charges', 'discount',
                  'paid_amount', 'payment_method', 'payment_date', 'notes']
        widgets = {
            'consultation_fee': forms.NumberInput(attrs={'class': 'form-control'}),
            'medicine_fee': forms.NumberInput(attrs={'class': 'form-control'}),
            'other_charges': forms.NumberInput(attrs={'class': 'form-control'}),
            'discount': forms.NumberInput(attrs={'class': 'form-control'}),
            'paid_amount': forms.NumberInput(attrs={'class': 'form-control'}),
            'payment_method': forms.Select(attrs={'class': 'form-select'}),
            'payment_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }
