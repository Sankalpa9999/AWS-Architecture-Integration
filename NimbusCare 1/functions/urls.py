from django.urls import path
from . import views

urlpatterns = [
   path('submit-mood/', views.submit_mood, name='submit_mood'),
    path('book-appointment/', views.book_appointment, name='book_appointment'),

    # Parent
    path('child-reports/', views.view_child_reports, name='view_child_reports'),
    path('child-reports/download/', views.download_child_reports_pdf, name='download_child_reports_pdf'),
    path('child-appointments/', views.view_child_appointments, name='view_child_appointments'),

    # Counselor
    
     path('create-report/<int:appointment_id>/', views.create_session_report, name='create_session_report'),
    path('manage-appointments/', views.manage_appointments, name='manage_appointments'),
    path('post-advice/', views.post_advice, name='post_advice'),
    
    #admin
    path('manage-users/', views.manage_users, name='manage_users'),
    path('admin/advice/manage/', views.manage_advice_articles, name='manage_advice_articles'),

]
