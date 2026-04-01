from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("complaints", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="complaint",
            name="ai_confidence",
            field=models.FloatField(default=0.0, help_text="Classifier confidence for predicted category (0–1)."),
        ),
        migrations.AddField(
            model_name="complaint",
            name="duplicate_probability",
            field=models.FloatField(default=0.0, help_text="Semantic similarity score vs existing complaints (0–1)."),
        ),
    ]
