from django.urls import path
from . import views

urlpatterns = [
    # Landing & Registration
    path('', views.landing_page, name='landing'),
    path('register/', views.register_view, name='register'),
    path('admin-register/', views.register_admin, name='register_admin'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Role-based Dashboard Views
    path('dashboard/patient/', views.patient_dashboard, name='patient_dashboard'),
    path('dashboard/parent/', views.parent_dashboard, name='parent_dashboard'),
    path('dashboard/counselor/', views.counselor_dashboard, name='counselor_dashboard'),
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),


    path('delete-mood/<int:mood_id>/', views.delete_mood, name='delete_mood'),
    
    # API views
    path("api/register/", views.api_register, name="api_register"),
    path("api/login/", views.api_login, name="api_login"),

    # Other function-specific routes...
    # For example: path('submit-mood/', views.submit_mood, name='submit_mood'),
]
