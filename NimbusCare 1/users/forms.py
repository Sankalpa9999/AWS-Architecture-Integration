from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, ParentChild

class RegistrationForm(UserCreationForm):
    full_name = forms.CharField(max_length=100)
    role = forms.ChoiceField(choices=[
        ('patient', 'Patient'),
        ('counselor', 'Counselor'),
        ('parent', 'Parent'),
    ])

    class Meta:
        model = User
        fields = ['username', 'email', 'full_name', 'role', 'password1', 'password2']

class LoginForm(AuthenticationForm):
    
    
    pass

class AdminRegisterForm(UserCreationForm):
    full_name = forms.CharField(max_length=100)

    class Meta:
        model = User
        fields = ['username', 'email', 'full_name', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'admin'
        if commit:
            user.save()
        return user

class LinkChildForm(forms.Form):
    search = forms.CharField(label='Search Patient Username or Name', required=False)

    def __init__(self, *args, **kwargs):
        self.parent = kwargs.pop('parent')
        super().__init__(*args, **kwargs)
        self.fields['child'] = forms.ModelChoiceField(
            queryset=User.objects.filter(role='patient'),
            required=False,
            widget=forms.Select(attrs={'class': 'form-control'})
        )

    def link(self, child):
        ParentChild.objects.create(parent=self.parent, child=child)