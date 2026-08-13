# Generated manually on 2026-08-08

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('psychology_app', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='service',
            name='indications',
            field=models.TextField(blank=True, verbose_name='Показания (для чего проводится)'),
        ),
        migrations.AddField(
            model_name='service',
            name='contraindications',
            field=models.TextField(blank=True, verbose_name='Противопоказания'),
        ),
        migrations.CreateModel(
            name='Specialist',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('full_name', models.CharField(max_length=200, verbose_name='ФИО')),
                ('photo', models.ImageField(blank=True, null=True, upload_to='specialists/', verbose_name='Фото')),
                ('position', models.CharField(blank=True, max_length=200, verbose_name='Специализация')),
                ('education', models.TextField(blank=True, verbose_name='Образование')),
                ('age', models.PositiveIntegerField(blank=True, null=True, verbose_name='Возраст')),
                ('experience_years', models.PositiveIntegerField(default=0, verbose_name='Стаж (лет)')),
                ('bio', models.TextField(blank=True, verbose_name='О себе')),
                ('is_active', models.BooleanField(default=True, verbose_name='Показывать на сайте')),
                ('order', models.PositiveIntegerField(default=0, verbose_name='Порядок отображения')),
            ],
            options={
                'verbose_name': 'Специалист',
                'verbose_name_plural': 'Специалисты',
                'ordering': ['order', 'full_name'],
            },
        ),
    ]
