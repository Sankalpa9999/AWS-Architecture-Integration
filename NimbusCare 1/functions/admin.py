from django.contrib import admin
from .models import Appointment, MoodEntry, SessionReport, AdvicePost, Report

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['patient', 'counselor', 'date', 'time', 'status']
    list_filter = ['status', 'date']
    search_fields = ['patient__username', 'counselor__username']

@admin.register(MoodEntry)
class MoodEntryAdmin(admin.ModelAdmin):
    list_display = ['patient', 'mood_level', 'submitted_at']
    list_filter = ['submitted_at']
    search_fields = ['patient__username', 'mood_level']

@admin.register(SessionReport)
class SessionReportAdmin(admin.ModelAdmin):
    list_display = ['child', 'counselor', 'session_date']
    search_fields = ['child__username', 'counselor__username']

@admin.register(AdvicePost)
class AdvicePostAdmin(admin.ModelAdmin):
    list_display = ['title', 'counselor', 'posted_at']
    search_fields = ['title', 'counselor__username']

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ['type', 'created_at']
