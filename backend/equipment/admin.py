from django.contrib import admin

from .models import Dataset, Equipment


@admin.register(Dataset)
class DatasetAdmin(admin.ModelAdmin):
    list_display = ("id", "original_name", "uploaded_at")
    search_fields = ("original_name",)


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = ("name", "equipment_type", "flowrate", "pressure", "temperature", "dataset")
    list_filter = ("equipment_type",)
