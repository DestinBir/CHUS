from django import forms
from .models import Entry, Exit

class EntryForm(forms.ModelForm):
    class Meta:
        model = Entry
        fields = ['description']  # Exclure 'operator' pour le sélectionner dynamiquement dans la vue
        widgets = {
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class ExitForm(forms.ModelForm):
    class Meta:
        model = Exit
        fields = ['description']  # Exclure 'operator' pour le sélectionner dynamiquement dans la vue
        widgets = {
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
