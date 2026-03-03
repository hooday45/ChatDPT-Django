from django import forms
from .models import JournalEntry

class JournalEntryForm(forms.ModelForm):
    class Meta:
        model = JournalEntry
        fields = ["text", "stress"]
        widgets = {
            "text": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 6,
                "placeholder": "What’s been on your mind today?"
            }),
            "stress": forms.NumberInput(attrs={
                "class": "form-control",
                "min": 1,
                "max": 10
            })
        }