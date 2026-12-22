
import csv

from django.contrib import admin
from django.http import HttpResponse

from .models import Analysis, Dataset


class DatasetInline(admin.TabularInline):
    model = Analysis
    extra = 0
    fields = ("name", "kind", "status", "created_at")
    readonly_fields = ("name", "kind", "status", "created_at")
    can_delete = False
    show_change_link = True


@admin.register(Dataset)
class DatasetAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "user",
        "n_rows",
        "n_cols",
        "created_at",
    )

    list_filter = ("created_at", "user")
    search_fields = ("name", "user__username")
    readonly_fields = ("preview", "created_at")

    inlines = [DatasetInline]

    def preview(self, obj):
        if not obj or not obj.file:
            return "Aucun fichier disponible"

        try:
            import pandas as pd

            df = pd.read_csv(obj.file.path)
            return df.head().to_html(
                classes="table",
                border=0,
            )
        except Exception as e:
            return f"Impossible de lire le fichier : {e}"

    preview.short_description = "Aperçu des premières lignes"
    preview.allow_tags = True


@admin.register(Analysis)
class AnalysisAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "user",
        "kind",
        "status",
        "dataset",
        "created_at",
    )

    list_filter = ("kind", "status", "created_at")
    search_fields = ("name", "user__username")
    readonly_fields = ("created_at",)

    actions = ["export_selected_csv"]

    @admin.action(description="Exporter la sélection en CSV")
    def export_selected_csv(self, request, queryset):
        response = HttpResponse(
            content_type="text/csv"
        )

        response["Content-Disposition"] = (
            'attachment; filename="analyses.csv"'
        )

        writer = csv.writer(response)

        writer.writerow([
            "Nom",
            "Utilisateur",
            "Type",
            "Statut",
            "Date",
        ])

        for analysis in queryset:
            writer.writerow([
                analysis.name,
                analysis.user.username,
                analysis.kind,
                analysis.status,
                analysis.created_at,
            ])

        return response
