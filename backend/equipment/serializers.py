from rest_framework import serializers

from .models import Dataset, Equipment


class EquipmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Equipment
        fields = [
            "id",
            "name",
            "equipment_type",
            "flowrate",
            "pressure",
            "temperature",
        ]


class DatasetSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Dataset
        fields = ["id", "uploaded_at", "original_name", "summary"]
