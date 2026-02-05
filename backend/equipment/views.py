from io import BytesIO

from django.http import FileResponse
from django.shortcuts import get_object_or_404
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Dataset, Equipment
from .serializers import DatasetSummarySerializer, EquipmentSerializer
from .utils import build_summary, load_equipment_dataframe


class UploadDatasetView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        if "file" not in request.data:
            return Response(
                {"detail": "CSV file is required with field name 'file'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        file_obj = request.data["file"]
        try:
            df = load_equipment_dataframe(file_obj)
        except Exception as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        summary = build_summary(df)
        dataset = Dataset.objects.create(
            original_name=file_obj.name,
            file=file_obj,
            summary=summary,
        )

        equipment_rows = [
            Equipment(
                dataset=dataset,
                name=row["name"],
                equipment_type=row["equipment_type"],
                flowrate=row["flowrate"],
                pressure=row["pressure"],
                temperature=row["temperature"],
            )
            for row in df.to_dict(orient="records")
        ]
        Equipment.objects.bulk_create(equipment_rows)

        # Keep only the last 5 datasets
        extra_datasets = list(Dataset.objects.order_by("-uploaded_at")[5:])
        for old_dataset in extra_datasets:
            old_dataset.delete()

        payload = DatasetSummarySerializer(dataset).data
        return Response(payload, status=status.HTTP_201_CREATED)


class LatestSummaryView(APIView):
    def get(self, request):
        dataset = Dataset.objects.order_by("-uploaded_at").first()
        if not dataset:
            return Response({"detail": "No datasets uploaded yet."}, status=status.HTTP_404_NOT_FOUND)
        return Response(DatasetSummarySerializer(dataset).data)


class HistorySummaryView(APIView):
    def get(self, request):
        datasets = Dataset.objects.order_by("-uploaded_at")[:5]
        return Response(DatasetSummarySerializer(datasets, many=True).data)


class EquipmentListView(APIView):
    def get(self, request, dataset_id):
        dataset = get_object_or_404(Dataset, id=dataset_id)
        equipment = dataset.equipment.all().order_by("name")
        return Response(EquipmentSerializer(equipment, many=True).data)


class PdfReportView(APIView):
    def get(self, request, dataset_id):
        dataset = get_object_or_404(Dataset, id=dataset_id)
        summary = dataset.summary or {}

        buffer = BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter

        y = height - 50
        pdf.setFont("Helvetica-Bold", 16)
        pdf.drawString(50, y, "Chemical Equipment Parameter Report")

        y -= 30
        pdf.setFont("Helvetica", 11)
        pdf.drawString(50, y, f"Dataset: {dataset.original_name}")
        y -= 18
        pdf.drawString(50, y, f"Uploaded: {dataset.uploaded_at:%Y-%m-%d %H:%M}")

        y -= 30
        pdf.setFont("Helvetica-Bold", 12)
        pdf.drawString(50, y, "Summary")
        y -= 18
        pdf.setFont("Helvetica", 11)
        pdf.drawString(50, y, f"Total Equipment: {summary.get('total_count', 0)}")
        y -= 16
        averages = summary.get("averages", {})
        pdf.drawString(50, y, f"Average Flowrate: {averages.get('flowrate', 0):.2f}")
        y -= 16
        pdf.drawString(50, y, f"Average Pressure: {averages.get('pressure', 0):.2f}")
        y -= 16
        pdf.drawString(50, y, f"Average Temperature: {averages.get('temperature', 0):.2f}")

        y -= 24
        pdf.setFont("Helvetica-Bold", 12)
        pdf.drawString(50, y, "Equipment Type Distribution")
        y -= 18
        pdf.setFont("Helvetica", 11)
        for eq_type, count in (summary.get("type_distribution") or {}).items():
            pdf.drawString(60, y, f"{eq_type}: {count}")
            y -= 14
            if y < 60:
                pdf.showPage()
                y = height - 50
                pdf.setFont("Helvetica", 11)

        pdf.showPage()
        pdf.save()

        buffer.seek(0)
        filename = f"equipment_report_{dataset.id}.pdf"
        return FileResponse(buffer, as_attachment=True, filename=filename)
