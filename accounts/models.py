from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_MAHASISWA = 'MAHASISWA'
    ROLE_PETUGAS = 'PETUGAS'

    ROLE_CHOICES = [
        (ROLE_MAHASISWA, 'Mahasiswa'),
        (ROLE_PETUGAS, 'Petugas'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_MAHASISWA)

    def is_mahasiswa(self):
        return self.role == self.ROLE_MAHASISWA

    def is_petugas(self):
        return self.role == self.ROLE_PETUGAS

    def is_admin_user(self):
        return self.is_superuser

    def __str__(self):
        return f'{self.username} ({self.get_role_display()})'
