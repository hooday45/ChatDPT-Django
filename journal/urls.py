from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("dashboard/", views.dashboard, name="dashboard"),

    path("journal/new/", views.entry_new, name="entry_new"),
    path("journal/", views.entry_list, name="entry_list"),

    path("journal/<int:pk>/", views.entry_detail, name="entry_detail"),
    path("journal/<int:pk>/edit/", views.entry_edit, name="entry_edit"),
    path("journal/<int:pk>/delete/", views.entry_delete, name="entry_delete"),

    path("api/stress-series/", views.stress_series, name="stress_series"),
    path("analytics/", views.analytics, name="analytics"),
]
