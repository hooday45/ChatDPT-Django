from django import forms
from .models import JournalEntry

class JournalEntryForm(forms.ModelForm):
    class Meta:
        model = JournalEntry
        fields = [
            "text",
            "stress",
            "sleep_hours",
            "screen_time_hours",
            "work_study_hours",
            "physical_activity_min",
            "meditation_min",
            "caffeine_mg",
            "alcohol_units",
        ]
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
            }),
            "sleep_hours": forms.NumberInput(attrs={
                "class": "form-control",
                "step": "0.1",
                "min": 0
            }),
            "screen_time_hours": forms.NumberInput(attrs={
                "class": "form-control",
                "step": "0.1",
                "min": 0
            }),
            "work_study_hours": forms.NumberInput(attrs={
                "class": "form-control",
                "step": "0.1",
                "min": 0
            }),
            "physical_activity_min": forms.NumberInput(attrs={
                "class": "form-control",
                "min": 0
            }),
            "meditation_min": forms.NumberInput(attrs={
                "class": "form-control",
                "min": 0
            }),
            "caffeine_mg": forms.NumberInput(attrs={
                "class": "form-control",
                "step": "0.1",
                "min": 0
            }),
            "alcohol_units": forms.NumberInput(attrs={
                "class": "form-control",
                "step": "0.1",
                "min": 0
            }),
        }