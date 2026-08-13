from django.db import models
from django.core.validators import MinValueValidator

class Service(models.Model):
    name = models.CharField('Название услуги', max_length=200)
    description = models.TextField('Описание', blank=True)
    indications = models.TextField('Показания (для чего проводится)', blank=True)
    contraindications = models.TextField('Противопоказания', blank=True)
    price = models.DecimalField('Цена (руб)', max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    is_active = models.BooleanField('Активна', default=True)

    class Meta:
        verbose_name = 'Услуга'
        verbose_name_plural = 'Услуги'
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.price} ₽)'


class MainPageSettings(models.Model):
    """
    Настройки главной страницы. Храним в одной записи (можно сделать Singleton через логику,
    но для админки достаточно одной строки).
    """
    hero_image = models.ImageField('Фоновое фото главной (hero)', upload_to='hero/', blank=True, null=True)
    hero_title = models.CharField('Заголовок на главной', max_length=255, blank=True)
    hero_subtitle = models.TextField('Подзаголовок на главной', blank=True)
    support_phone = models.CharField('Телефон поддержки (в шапке и подвале)', max_length=50, blank=True)
    office_address = models.CharField('Адрес офиса (для писем о подтверждении записи)', max_length=300, blank=True)

    class Meta:
        verbose_name = 'Настройки главной страницы'
        verbose_name_plural = 'Настройки главной страницы'

    def __str__(self):
        return 'Настройки главной'


class AboutUs(models.Model):
    content = models.TextField('Текст раздела “О нас”')
    updated_at = models.DateTimeField('Обновлено', auto_now=True)

    class Meta:
        verbose_name = 'О нас'
        verbose_name_plural = 'О нас'

    def __str__(self):
        return 'О нас'


class Specialist(models.Model):
    full_name = models.CharField('ФИО', max_length=200)
    photo = models.ImageField('Фото', upload_to='specialists/', blank=True, null=True)
    position = models.CharField('Специализация', max_length=200, blank=True)
    education = models.TextField('Образование', blank=True)
    age = models.PositiveIntegerField('Возраст', null=True, blank=True)
    experience_years = models.PositiveIntegerField('Стаж (лет)', default=0)
    bio = models.TextField('О себе', blank=True)
    is_active = models.BooleanField('Показывать на сайте', default=True)
    order = models.PositiveIntegerField('Порядок отображения', default=0)

    class Meta:
        verbose_name = 'Специалист'
        verbose_name_plural = 'Специалисты'
        ordering = ['order', 'full_name']

    def __str__(self):
        return self.full_name


class Appointment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'На рассмотрении'),
        ('accepted', 'Принята'),
        ('rejected', 'Отклонена'),
    ]

    client_name = models.CharField('Имя клиента', max_length=150)
    client_email = models.EmailField('Email клиента', blank=True)
    client_phone = models.CharField('Телефон', max_length=50, blank=True)
    service = models.ForeignKey(Service, verbose_name='Запрашиваемая услуга', on_delete=models.SET_NULL, null=True, blank=True)
    preferred_date = models.DateField('Желаемая дата', null=True, blank=True)
    message = models.TextField('Сообщение/пожелания', blank=True)
    status = models.CharField('Статус заявки', max_length=20, choices=STATUS_CHOICES, default='pending')
    rejection_reason = models.TextField('Причина отклонения', blank=True, help_text='Заполняется при отклонении')
    confirmed_date = models.DateField('Дата приёма (подтверждена)', null=True, blank=True)
    confirmed_time = models.TimeField('Время приёма', null=True, blank=True)
    specialist = models.ForeignKey(
        Specialist, verbose_name='Назначенный специалист',
        on_delete=models.SET_NULL, null=True, blank=True,
        related_name='appointments',
    )
    created_at = models.DateTimeField('Дата заявки', auto_now_add=True)

    class Meta:
        verbose_name = 'Запись (заявка)'
        verbose_name_plural = 'Записи (заявки)'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.client_name} — {self.get_status_display()}'