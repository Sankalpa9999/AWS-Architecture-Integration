from django import forms
from .models import Appointment, MoodEntry, AdvicePost

class MoodEntryForm(forms.ModelForm):
    class Meta:
        model = MoodEntry
        fields = ['mood_level', 'note']
        widgets = {
            'mood_level': forms.NumberInput(attrs={
                'type': 'range',
                'min': 1,
                'max': 10,
                'step': 1,
                'class': 'form-range',
                'id': 'moodSlider',
                'oninput': 'updateMoodLabel(this.value)'
            }),
            'note': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class AppointmentBookingForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['counselor', 'date', 'time']
        widgets = {
            'counselor': forms.Select(attrs={'class': 'form-control'}),
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
        }

class AdvicePostForm(forms.ModelForm):
    class Meta:
        model = AdvicePost
        fields = ['title', 'content']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }
