from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count
from django.db.models.functions import TruncDate
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.http import JsonResponse
from .ml.predict import predict_risk_level
from .forms import JournalEntryForm
from .models import JournalEntry

# Create your views here.

def home(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    return render(request, "home.html")

@login_required
def dashboard(request):
    user = request.user
    now = timezone.now()
    week_ago = now - timedelta(days=7)
    month_ago = now - timedelta(days=30)

    qs = JournalEntry.objects.filter(user=user)

    total_entries = qs.count()
    avg_week = qs.filter(created_at__gte=week_ago).aggregate(a=Avg("stress"))["a"]
    avg_month = qs.filter(created_at__gte=month_ago).aggregate(a=Avg("stress"))["a"]

    context = {
        "total_entries": total_entries,
        "avg_week": round(avg_week, 2) if avg_week is not None else None,
        "avg_month": round(avg_month, 2) if avg_month is not None else None,
    }
    return render(request, "dashboard.html", context)


@login_required
def entry_new(request):
    if request.method == "POST":
        form = JournalEntryForm(request.POST)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.user = request.user

            if entry.sentiment_score is None:
                entry.sentiment_score = 0.0

            entry.save()

            try:
                prediction, feature_row = predict_risk_level(entry)
                entry.predicted_risk_level = str(prediction).lower()
                entry.ml_meta = {"features_used": feature_row}
                entry.save(update_fields=["predicted_risk_level", "ml_meta"])
            except Exception as e:
                entry.ml_meta = {"prediction_error": str(e)}
                entry.save(update_fields=["ml_meta"])

            return redirect("entry_list")
    else:
        form = JournalEntryForm()

    return render(request, "journal/entry_new.html", {"form": form})


@login_required
def entry_list(request):
    entries = JournalEntry.objects.filter(user=request.user)
    return render(request, "journal/entry_list.html", {"entries": entries})

@login_required
def entry_detail(request, pk):
    entry = get_object_or_404(JournalEntry, pk=pk, user=request.user)
    return render(request, "journal/entry_detail.html", {"entry": entry})

@login_required
def entry_edit(request, pk):
    entry = get_object_or_404(JournalEntry, pk=pk, user=request.user)

    if request.method == "POST":
        form = JournalEntryForm(request.POST, instance=entry)
        if form.is_valid():
            entry = form.save()

            if entry.sentiment_score is None:
                entry.sentiment_score = 0.0
                entry.save(update_fields=["sentiment_score"])

            try:
                prediction, feature_row = predict_risk_level(entry)
                entry.predicted_risk_level = str(prediction).lower()
                entry.ml_meta = {"features_used": feature_row}
                entry.save(update_fields=["predicted_risk_level", "ml_meta"])
            except Exception as e:
                entry.ml_meta = {"prediction_error": str(e)}
                entry.save(update_fields=["ml_meta"])

            return redirect("entry_detail", pk=entry.pk)
    else:
        form = JournalEntryForm(instance=entry)

    return render(request, "journal/entry_edit.html", {"form": form, "entry": entry})

@login_required
def entry_delete(request, pk):
    entry = get_object_or_404(JournalEntry, pk=pk, user=request.user)

    if request.method == "POST":
        entry.delete()
        return redirect("entry_list")

    return render(request, "journal/entry_confirm_delete.html", {"entry": entry})

@login_required
def stress_series(request):
    """
    Returns last 30 days of stress entries as:
    { labels: ["2026-03-01", ...], values: [6, 4, ...] }
    """
    days = int(request.GET.get("days", 30))

    qs = (
        JournalEntry.objects
        .filter(user=request.user, created_at__gte=timezone.now() - timedelta(days=days))
        .order_by("created_at")
        .values("created_at", "stress")
    )

    labels = [row["created_at"].date().isoformat() for row in qs]
    values = [row["stress"] for row in qs]

    return JsonResponse({"labels": labels, "values": values})

@login_required
def analytics(request):
    qs = JournalEntry.objects.filter(user=request.user)

    now = timezone.now()
    week_qs = qs.filter(created_at__gte=now - timedelta(days=7))
    month_qs = qs.filter(created_at__gte=now - timedelta(days=30))

    weekly_risk = summarize_risk(week_qs)
    monthly_risk = summarize_risk(month_qs)
    overall_risk = summarize_risk(qs)

    risk_distribution = {
        "low": qs.filter(predicted_risk_level="low").count(),
        "medium": qs.filter(predicted_risk_level="medium").count(),
        "high": qs.filter(predicted_risk_level="high").count(),
    }

    total_entries = qs.count()
    avg_all = qs.aggregate(a=Avg("stress"))["a"]
    avg_all = round(avg_all, 2) if avg_all is not None else None

    # stress distribution: {1: 2, 2: 0, ..., 10: 5}
    dist_qs = qs.values("stress").annotate(c=Count("id")).order_by("stress")
    distribution = {i: 0 for i in range(1, 11)}
    for row in dist_qs:
        distribution[row["stress"]] = row["c"]

    # entries per day (last 14 days)
    since = timezone.now() - timedelta(days=14)
    per_day_qs = (
        qs.filter(created_at__gte=since)
          .annotate(day=TruncDate("created_at"))
          .values("day")
          .annotate(c=Count("id"), avg=Avg("stress"))
          .order_by("day")
    )

    per_day_labels = [row["day"].isoformat() for row in per_day_qs]
    per_day_counts = [row["c"] for row in per_day_qs]
    per_day_avg = [round(row["avg"], 2) if row["avg"] is not None else None for row in per_day_qs]

    context = {
        "total_entries": total_entries,
        "avg_all": avg_all,
        "distribution_labels": list(distribution.keys()),
        "distribution_values": list(distribution.values()),
        "per_day_labels": per_day_labels,
        "per_day_counts": per_day_counts,
        "per_day_avg": per_day_avg,
        "weekly_risk": weekly_risk,
        "monthly_risk": monthly_risk,
        "overall_risk": overall_risk,
        "risk_distribution_labels": list(risk_distribution.keys()),
        "risk_distribution_values": list(risk_distribution.values()),
    }
    return render(request, "analytics.html", context)

def risk_to_score(risk):
    mapping = {
        "low": 1,
        "medium": 2,
        "high": 3,
    }
    return mapping.get(risk)


def score_to_risk(avg_score):
    if avg_score is None:
        return None
    if avg_score < 1.5:
        return "low"
    elif avg_score < 2.5:
        return "medium"
    return "high"


def summarize_risk(queryset):
    risks = [
        risk_to_score(entry.predicted_risk_level)
        for entry in queryset
        if entry.predicted_risk_level
    ]

    if not risks:
        return {
            "label": None,
            "avg_score": None,
            "count": 0,
            "low": 0,
            "medium": 0,
            "high": 0,
        }

    avg_score = sum(risks) / len(risks)

    return {
        "label": score_to_risk(avg_score),
        "avg_score": round(avg_score, 2),
        "count": len(risks),
        "low": queryset.filter(predicted_risk_level="low").count(),
        "medium": queryset.filter(predicted_risk_level="medium").count(),
        "high": queryset.filter(predicted_risk_level="high").count(),
    }