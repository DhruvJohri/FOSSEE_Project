from django.urls import path

from .views import (
    EquipmentListView,
    HistorySummaryView,
    LatestSummaryView,
    PdfReportView,
    UploadDatasetView,
)

urlpatterns = [
    path("upload/", UploadDatasetView.as_view()),
    path("summary/latest/", LatestSummaryView.as_view()),
    path("summary/history/", HistorySummaryView.as_view()),
    path("equipment/<int:dataset_id>/", EquipmentListView.as_view()),
    path("report/<int:dataset_id>/", PdfReportView.as_view()),
]
