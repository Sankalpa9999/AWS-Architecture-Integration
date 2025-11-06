from django.contrib.auth.models import AbstractUser
from django.db import models

ROLE_CHOICES = [
    ('patient', 'Patient'),
    ('counselor', 'Counselor'),
    ('parent', 'Parent'),
    ('admin', 'Admin'),
]

class User(AbstractUser):
    full_name = models.CharField(max_length=100)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)


class ParentChild(models.Model):
    parent = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'parent'},
        related_name='parent_links'
    )
    child = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'patient'},
        related_name='child_links'
    )

    def __str__(self):
        return f"{self.parent.username} ↔ {self.child.username}"
