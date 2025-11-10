from django import forms
from Authentication.models import Child

class ChildForm(forms.ModelForm):
    class Meta:
        model = Child
        fields = ['first_name', 'last_name', 'age', 'level']