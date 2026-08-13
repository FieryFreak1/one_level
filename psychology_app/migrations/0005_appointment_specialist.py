import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('psychology_app', '0004_appointment_confirmed_date_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='appointment',
            name='specialist',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='appointments',
                to='psychology_app.specialist',
                verbose_name='Назначенный специалист',
            ),
        ),
    ]