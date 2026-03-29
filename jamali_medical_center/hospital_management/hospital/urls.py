from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('', views.login_view, name='login'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Doctors
    path('doctors/', views.doctor_list, name='doctor_list'),
    path('doctors/add/', views.doctor_add, name='doctor_add'),
    path('doctors/<int:pk>/', views.doctor_detail, name='doctor_detail'),
    path('doctors/<int:pk>/edit/', views.doctor_edit, name='doctor_edit'),
    path('doctors/<int:pk>/delete/', views.doctor_delete, name='doctor_delete'),

    # Patients
    path('patients/', views.patient_list, name='patient_list'),
    path('patients/add/', views.patient_add, name='patient_add'),
    path('patients/<int:pk>/', views.patient_detail, name='patient_detail'),
    path('patients/<int:pk>/edit/', views.patient_edit, name='patient_edit'),
    path('patients/<int:pk>/delete/', views.patient_delete, name='patient_delete'),

    # OPD
    path('opd/', views.opd_list, name='opd_list'),
    path('opd/add/', views.opd_add, name='opd_add'),
    path('opd/<int:pk>/', views.opd_detail, name='opd_detail'),
    path('opd/<int:pk>/edit/', views.opd_edit, name='opd_edit'),
    path('opd/<int:pk>/delete/', views.opd_delete, name='opd_delete'),

    # Treatments
    path('opd/<int:opd_pk>/treatment/add/', views.treatment_add, name='treatment_add'),
    path('treatment/<int:pk>/delete/', views.treatment_delete, name='treatment_delete'),

    # Appointments
    path('appointments/', views.appointment_list, name='appointment_list'),
    path('appointments/add/', views.appointment_add, name='appointment_add'),
    path('appointments/<int:pk>/edit/', views.appointment_edit, name='appointment_edit'),
    path('appointments/<int:pk>/delete/', views.appointment_delete, name='appointment_delete'),

    # Invoices
    path('invoices/', views.invoice_list, name='invoice_list'),
    path('invoices/create/<int:opd_pk>/', views.invoice_create, name='invoice_create'),
    path('invoices/<int:pk>/', views.invoice_detail, name='invoice_detail'),
    path('invoices/<int:pk>/print/', views.invoice_print, name='invoice_print'),

    # Reports
    path('reports/', views.reports, name='reports'),

    # AJAX
    path('api/patients/search/', views.patient_search_ajax, name='patient_search_ajax'),
]
