from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

# Create your models here.

class JournalEntry(models.Model):
    RISK_LEVEL_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="journal_entries"
    )

    text = models.TextField()

    # user self-rating
    stress = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)]
    )

    # wellness / behavior inputs for KNN
    sleep_hours = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )
    screen_time_hours = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )
    work_study_hours = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )
    physical_activity_min = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )
    meditation_min = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )
    caffeine_mg = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )
    alcohol_units = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )

    # ML-generated / ML-ready fields
    sentiment_score = models.FloatField(null=True, blank=True)
    predicted_stress = models.IntegerField(null=True, blank=True)
    predicted_risk_level = models.CharField(
        max_length=10,
        choices=RISK_LEVEL_CHOICES,
        null=True,
        blank=True
    )
    ml_meta = models.JSONField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} - {self.created_at:%Y-%m-%d} (stress {self.stress})"