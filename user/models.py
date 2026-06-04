from django.contrib.auth.models import AbstractUser
from django.db import models

from manager.models import Church   

class User(AbstractUser):
    class Role(models.TextChoices):
        SUPERVISEUR = "Superviseur", "Superviseur"
        ADMIN = "Admin", "Admin"
        SECRETAIRE = "Secrétaire", "Secrétaire"
        COMPT = "Compt", "Compt"

    base_role = Role.SUPERVISEUR

    role = models.CharField(max_length=20, choices=Role.choices, default=base_role)
    church = models.ForeignKey(Church, on_delete=models.SET_NULL, null=True, blank=True)
    number = models.CharField(max_length=13, null=True, blank=True)
    
    def get_id(self):
        return f"OPERATEUR-#{self.id}"
    
    
