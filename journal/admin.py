from django.contrib import admin
from .models import JournalEntry

# Register your models here.

@admin.register(JournalEntry)
class JournalEntryAdmin(admin.ModelAdmin):
    list_display = ("user", "stress", "created_at")
    search_fields = ("user__username", "text")
    list_filter = ("stress", "created_at")