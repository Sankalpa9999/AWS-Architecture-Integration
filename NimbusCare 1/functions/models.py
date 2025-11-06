
from django.db import models
from users.models import User

class Appointment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='appointments', limit_choices_to={'role': 'patient'})
    counselor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='counseling_sessions', limit_choices_to={'role': 'counselor'})
    date = models.DateField()
    time = models.TimeField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.patient.username} with {self.counselor.username} on {self.date}"


class MoodEntry(models.Model):
    patient = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'patient'})
    mood_level = models.IntegerField()
    note = models.TextField(blank=True, null=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.patient.username} - {self.mood_level}"
    def get_mood_color(self):
        mood_colors = {
            1: 'danger', 2: 'danger', 3: 'warning', 4: 'warning',
            5: 'secondary', 6: 'info', 7: 'info', 8: 'success',
            9: 'success', 10: 'primary'
        }
        return mood_colors.get(self.mood_level, 'secondary')
    
    def get_mood_icon(self):
        mood_icons = {
            1: 'sad-cry', 2: 'sad-tear', 3: 'frown', 4: 'tired',
            5: 'meh', 6: 'smile', 7: 'grin', 8: 'laugh',
            9: 'grin-stars', 10: 'grin-hearts'
        }
        return mood_icons.get(self.mood_level, 'meh')


class SessionReport(models.Model):
    child = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'patient'},
        related_name='child_reports'  # ✅ Unique reverse name
    )
    counselor = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        limit_choices_to={'role': 'counselor'},
        related_name='counselor_reports'  # ✅ Unique reverse name
    )
    session_date = models.DateField()
    summary = models.TextField()

    def __str__(self):
        return f"Report for {self.child.username} - {self.session_date}"


class AdvicePost(models.Model):
    counselor = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'counselor'})
    title = models.CharField(max_length=255)
    content = models.TextField()
    posted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title 

class Report(models.Model):
    type = models.CharField(max_length=100)
    metrics = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)