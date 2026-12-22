from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [("analyzer", "0001_initial")]
    operations = [migrations.AlterField(model_name="analysis", name="kind", field=models.CharField(choices=[("rapide", "Analyse rapide"), ("combinatoire", "Analyse combinatoire"), ("statistique", "Statistique inférentielle"), ("algebre", "Algèbre linéaire"), ("tendance", "Tendance & Extrapolation"), ("pandas", "Pandas"), ("seaborn", "Seaborn")], max_length=20))]
