from django.contrib import admin
from .models import JournalEntry

# Register your models here.

@admin.register(JournalEntry)
class JournalEntryAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "stress",
        "predicted_risk_level",
        "sleep_hours",
        "screen_time_hours",
        "created_at",
    )
    search_fields = ("user__username", "text")
    list_filter = ("stress", "predicted_risk_level", "created_at")