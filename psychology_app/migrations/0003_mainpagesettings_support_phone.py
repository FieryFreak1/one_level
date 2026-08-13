# Generated manually on 2026-08-08

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('psychology_app', '0002_service_fields_specialist'),
    ]

    operations = [
        migrations.AddField(
            model_name='mainpagesettings',
            name='support_phone',
            field=models.CharField(blank=True, max_length=50, verbose_name='Телефон поддержки (в шапке и подвале)'),
        ),
    ]
