from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Doctor(models.Model):
    SPECIALIZATION_CHOICES = [
        ('General', 'General Physician'),
        ('Cardiology', 'Cardiology'),
        ('Neurology', 'Neurology'),
        ('Orthopedics', 'Orthopedics'),
        ('Pediatrics', 'Pediatrics'),
        ('Gynecology', 'Gynecology'),
        ('Dermatology', 'Dermatology'),
        ('ENT', 'ENT'),
        ('Ophthalmology', 'Ophthalmology'),
        ('Psychiatry', 'Psychiatry'),
        ('Oncology', 'Oncology'),
        ('Urology', 'Urology'),
        ('Gastroenterology', 'Gastroenterology'),
    ]

    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Inactive', 'Inactive'),
        ('On Leave', 'On Leave'),
    ]

    name = models.CharField(max_length=200)
    specialization = models.CharField(max_length=100, choices=SPECIALIZATION_CHOICES, default='General')
    phone = models.CharField(max_length=15)
    email = models.EmailField(blank=True, null=True)
    fee = models.DecimalField(max_digits=10, decimal_places=2)
    experience_years = models.IntegerField(default=0)
    qualification = models.CharField(max_length=200, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Active')
    available_days = models.CharField(max_length=200, default='Mon-Sat', blank=True)
    profile_image = models.ImageField(upload_to='doctors/', blank=True, null=True)
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Dr. {self.name} - {self.specialization}"

    def total_patients(self):
        return self.opdrecord_set.values('patient').distinct().count()

    def total_revenue(self):
        from django.db.models import Sum
        total = self.opdrecord_set.aggregate(
            total=Sum('treatment__fee')
        )['total'] or 0
        return total + (self.fee * self.opdrecord_set.count())

    class Meta:
        ordering = ['name']


class Patient(models.Model):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]

    BLOOD_GROUP_CHOICES = [
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
        ('O+', 'O+'), ('O-', 'O-'),
    ]

    patient_id = models.CharField(max_length=20, unique=True, blank=True)
    name = models.CharField(max_length=200)
    age = models.IntegerField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    phone = models.CharField(max_length=15)
    email = models.EmailField(blank=True, null=True)
    address = models.TextField()
    blood_group = models.CharField(max_length=5, choices=BLOOD_GROUP_CHOICES, blank=True)
    emergency_contact = models.CharField(max_length=15, blank=True)
    emergency_contact_name = models.CharField(max_length=100, blank=True)
    allergies = models.TextField(blank=True)
    medical_history = models.TextField(blank=True)
    profile_image = models.ImageField(upload_to='patients/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.patient_id} - {self.name}"

    def save(self, *args, **kwargs):
        if not self.patient_id:
            last = Patient.objects.order_by('-id').first()
            last_id = last.id if last else 0
            self.patient_id = f"PID-{str(last_id + 1).zfill(5)}"
        super().save(*args, **kwargs)

    def total_visits(self):
        return self.opdrecord_set.count()

    def last_visit(self):
        last = self.opdrecord_set.order_by('-date').first()
        return last.date if last else None

    def total_spent(self):
        from django.db.models import Sum
        return self.opdrecord_set.aggregate(
            total=Sum('treatment__fee')
        )['total'] or 0

    class Meta:
        ordering = ['-created_at']


class OPDRecord(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('In Progress', 'In Progress'),
        ('Completed', 'Completed'),
        ('Follow Up', 'Follow Up'),
        ('Cancelled', 'Cancelled'),
    ]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    date = models.DateField(default=timezone.now)
    time = models.TimeField(default=timezone.now)
    symptoms = models.TextField()
    diagnosis = models.TextField()
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    follow_up_date = models.DateField(blank=True, null=True)
    bp = models.CharField(max_length=20, blank=True, help_text="Blood Pressure e.g. 120/80")
    temperature = models.CharField(max_length=10, blank=True, help_text="Temperature in °F")
    pulse = models.CharField(max_length=10, blank=True, help_text="Pulse rate per minute")
    weight = models.CharField(max_length=10, blank=True, help_text="Weight in kg")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"OPD-{self.id} | {self.patient.name} | {self.date}"

    def total_bill(self):
        treatment_fees = sum(t.fee for t in self.treatment_set.all())
        return self.doctor.fee + treatment_fees

    class Meta:
        ordering = ['-date', '-time']


class Treatment(models.Model):
    opd_record = models.ForeignKey(OPDRecord, on_delete=models.CASCADE)
    medicine_name = models.CharField(max_length=200)
    dosage = models.CharField(max_length=100, blank=True, help_text="e.g. 500mg twice daily")
    quantity = models.IntegerField(default=1)
    duration_days = models.IntegerField(default=1, help_text="Duration in days")
    instructions = models.TextField(blank=True, help_text="Special instructions")
    fee = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField(default=timezone.now)

    def __str__(self):
        return f"{self.medicine_name} for {self.opd_record.patient.name}"

    def total_cost(self):
        return self.fee * self.quantity

    class Meta:
        ordering = ['-date']


class Appointment(models.Model):
    STATUS_CHOICES = [
        ('Scheduled', 'Scheduled'),
        ('Confirmed', 'Confirmed'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
        ('No Show', 'No Show'),
    ]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    date = models.DateField()
    time = models.TimeField()
    reason = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Scheduled')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Apt-{self.id} | {self.patient.name} | {self.date} {self.time}"

    class Meta:
        ordering = ['date', 'time']


class Invoice(models.Model):
    STATUS_CHOICES = [
        ('Unpaid', 'Unpaid'),
        ('Paid', 'Paid'),
        ('Partial', 'Partial'),
    ]

    PAYMENT_METHOD_CHOICES = [
        ('Cash', 'Cash'),
        ('Card', 'Card'),
        ('Bank Transfer', 'Bank Transfer'),
        ('Online', 'Online'),
    ]

    opd_record = models.OneToOneField(OPDRecord, on_delete=models.CASCADE)
    invoice_number = models.CharField(max_length=20, unique=True, blank=True)
    consultation_fee = models.DecimalField(max_digits=10, decimal_places=2)
    medicine_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    other_charges = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Unpaid')
    payment_method = models.CharField(max_length=30, choices=PAYMENT_METHOD_CHOICES, blank=True)
    payment_date = models.DateField(blank=True, null=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"INV-{self.invoice_number} | {self.opd_record.patient.name}"

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            last = Invoice.objects.order_by('-id').first()
            last_id = last.id if last else 0
            self.invoice_number = f"INV-{str(last_id + 1).zfill(6)}"
        self.total_amount = self.consultation_fee + self.medicine_fee + self.other_charges - self.discount
        if self.paid_amount >= self.total_amount:
            self.status = 'Paid'
        elif self.paid_amount > 0:
            self.status = 'Partial'
        super().save(*args, **kwargs)

    def balance_due(self):
        return self.total_amount - self.paid_amount

    class Meta:
        ordering = ['-created_at']
