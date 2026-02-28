from django.urls import path

from apps.show_time.views import (
    ShowTimeDetailView,
    ShowTimeCreateView
)

app_name = "show_time"

urlpatterns = [
    path('create/', ShowTimeCreateView.as_view(), name="create"),
    path("retrieve/<str:show_time_id>/", ShowTimeDetailView.as_view(), name="detail"),
]
