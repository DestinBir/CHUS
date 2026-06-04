from django import forms
from .models import *  

class UserForm1(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'role', 'number']
        
        labels = {
            'username': 'Username',
            'role': 'Role',
            'number': 'Number',
        }
        
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'role': forms.Select(attrs={'class': 'form-control'}),
            'number': forms.TextInput(attrs={'class': 'form-control'}),
        }


class UserForm2(forms.Form):
    class Meta:
        model = User
        fields = ['username', 'role', 'number']
        
        labels = {
            'username': 'Username',
            'number': 'Number',
        }
        
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'number': forms.TextInput(attrs={'class': 'form-control'}),
        }
