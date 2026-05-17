from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="business",
            name="image_caption",
            field=models.CharField(blank=True, max_length=180),
        ),
        migrations.AddField(
            model_name="business",
            name="image_source",
            field=models.CharField(blank=True, max_length=220),
        ),
        migrations.AddField(
            model_name="business",
            name="image_url",
            field=models.CharField(blank=True, max_length=500),
        ),
    ]
