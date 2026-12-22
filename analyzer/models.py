from django.conf import settings
from django.db import models


class Dataset(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="datasets")
    name = models.CharField(max_length=255)
    file = models.FileField(upload_to="datasets/%Y/%m/")
    n_rows = models.IntegerField(default=0)
    n_cols = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name


class Analysis(models.Model):
    KINDS = [
        ("rapide", "Analyse rapide"), ("combinatoire", "Analyse combinatoire"),
        ("statistique", "Statistique inférentielle"), ("algebre", "Algèbre linéaire"),
        ("tendance", "Tendance & Extrapolation"), ("pandas", "Pandas"), ("seaborn", "Seaborn"),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="analyses")
    name = models.CharField(max_length=255)
    kind = models.CharField(max_length=20, choices=KINDS)
    status = models.CharField(max_length=20, default="Terminée")
    dataset = models.ForeignKey(Dataset, null=True, blank=True, on_delete=models.SET_NULL)
    params = models.JSONField(default=dict, blank=True)
    result = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name_plural = "analyses"

    def __str__(self):
        return self.name
