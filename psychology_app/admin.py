from django.contrib import admin, messages
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.conf import settings
from django.utils.html import format_html
from .models import Service, MainPageSettings, AboutUs, Appointment, Specialist

# Оформление шапки админки
admin.site.site_header = 'Психология & Гармония — панель администратора'
admin.site.site_title = 'Психология & Гармония'
admin.site.index_title = 'Управление сайтом'


def send_appointment_status_email(appointment):
    """
    Отправляет клиенту письмо о смене статуса заявки.
    Если у клиента не указан email — ничего не делает.
    Возвращает True, если письмо было отправлено (или хотя бы отправлено в консоль).
    """
    if not appointment.client_email:
        return False

    service_name = appointment.service.name if appointment.service else 'услугу'

    if appointment.status == 'accepted':
        subject = 'Ваша заявка одобрена — Психология & Гармония'

        if appointment.confirmed_date and appointment.confirmed_time:
            when = f'{appointment.confirmed_date.strftime("%d.%m.%Y")} в {appointment.confirmed_time.strftime("%H:%M")}'
            schedule_line = f'Дата и время приёма: {when}\n'
        else:
            schedule_line = 'Мы свяжемся с вами по указанному телефону, чтобы согласовать точное время.\n'

        specialist_line = f'Ваш специалист: {appointment.specialist.full_name}\n' if appointment.specialist else ''

        main_settings = MainPageSettings.objects.first()
        address_line = f'Адрес: {main_settings.office_address}\n' if main_settings and main_settings.office_address else ''

        body = (
            f'Здравствуйте, {appointment.client_name}!\n\n'
            f'Ваша заявка на «{service_name}» одобрена.\n'
            f'{schedule_line}'
            f'{specialist_line}'
            f'{address_line}\n'
            f'С уважением,\nПсихология & Гармония'
        )
    elif appointment.status == 'rejected':
        subject = 'По вашей заявке — Психология & Гармония'
        reason = appointment.rejection_reason.strip() if appointment.rejection_reason else 'причина не указана'
        body = (
            f'Здравствуйте, {appointment.client_name}!\n\n'
            f'К сожалению, ваша заявка на «{service_name}» отклонена.\n'
            f'Причина: {reason}\n\n'
            f'Вы можете подать заявку повторно или связаться с нами для уточнения деталей.\n\n'
            f'С уважением,\nПсихология & Гармония'
        )
    else:
        return False

    send_mail(
        subject,
        body,
        settings.DEFAULT_FROM_EMAIL,
        [appointment.client_email],
        fail_silently=True,
    )
    return True


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name',)
    list_editable = ('price', 'is_active')
    list_per_page = 25
    fieldsets = (
        (None, {
            'fields': ('name', 'price', 'is_active'),
        }),
        ('Подробности для карточки услуги', {
            'fields': ('description', 'indications', 'contraindications'),
        }),
    )


@admin.register(Specialist)
class SpecialistAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'position', 'experience_years', 'is_active', 'order')
    list_filter = ('is_active',)
    search_fields = ('full_name', 'position')
    list_editable = ('order', 'is_active')

@admin.register(MainPageSettings)
class MainPageSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ('Фоновое изображение', {
            'fields': ('hero_image',),
        }),
        ('Текст на главной', {
            'fields': ('hero_title', 'hero_subtitle'),
        }),
        ('Контакты', {
            'fields': ('support_phone', 'office_address'),
        }),
    )

    def has_add_permission(self, request):
        if MainPageSettings.objects.exists():
            return False
        return super().has_add_permission(request)

@admin.register(AboutUs)
class AboutUsAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        if AboutUs.objects.exists():
            return False
        return super().has_add_permission(request)

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('client_name', 'client_email', 'service', 'specialist', 'preferred_date', 'status_badge', 'created_at')
    list_filter = ('status', 'service', 'specialist')
    search_fields = ('client_name', 'client_email', 'client_phone')
    readonly_fields = ('created_at',)
    date_hierarchy = 'created_at'
    list_per_page = 20
    ordering = ('-created_at',)

    STATUS_COLORS = {
        'pending': ('#FCEFD9', '#8A6520'),
        'accepted': ('#E4EFE8', '#2F6B4B'),
        'rejected': ('#F7E6E3', '#A33B2A'),
    }

    def status_badge(self, obj):
        bg, fg = self.STATUS_COLORS.get(obj.status, ('#eee', '#333'))
        return format_html(
            '<span style="background:{}; color:{}; padding:4px 12px; '
            'border-radius:999px; font-size:12px; font-weight:600; white-space:nowrap;">{}</span>',
            bg, fg, obj.get_status_display(),
        )
    status_badge.short_description = 'Статус'
    status_badge.admin_order_field = 'status'

    fieldsets = (
        ('Клиент', {
            'fields': ('client_name', 'client_email', 'client_phone', 'message'),
        }),
        ('Детали заявки', {
            'fields': ('service', 'preferred_date'),
        }),
        ('Статус и причина отклонения', {
            'fields': ('status', 'rejection_reason', 'confirmed_date', 'confirmed_time', 'specialist'),
        }),
        ('Служебное', {
            'fields': ('created_at',),
            'classes': ('collapse',),
        }),
    )

    actions = ['accept_appointments', 'reject_appointments']

    def accept_appointments(self, request, queryset):
        sent_count = 0
        for appointment in queryset:
            appointment.status = 'accepted'
            appointment.rejection_reason = ''
            appointment.save()
            if send_appointment_status_email(appointment):
                sent_count += 1
        self.message_user(
            request,
            f'Заявок одобрено: {queryset.count()}. Писем отправлено: {sent_count}. '
            f'Не забудь открыть каждую заявку отдельно и назначить специалиста — при групповом действии это не задаётся.',
            level=messages.SUCCESS,
        )
    accept_appointments.short_description = 'Принять выбранные заявки (+ письмо клиенту)'

    def reject_appointments(self, request, queryset):
        sent_count = 0
        for appointment in queryset:
            appointment.status = 'rejected'
            if not appointment.rejection_reason.strip():
                appointment.rejection_reason = 'Причина не указана'
            appointment.save()
            if send_appointment_status_email(appointment):
                sent_count += 1
        self.message_user(
            request,
            f'Заявок отклонено: {queryset.count()}. Писем отправлено: {sent_count}. '
            f'Если хочешь указать индивидуальную причину для каждой заявки — открой её отдельно и заполни поле "Причина отклонения" перед сохранением.',
            level=messages.WARNING,
        )
    reject_appointments.short_description = 'Отклонить выбранные заявки (+ письмо клиенту)'

    def save_model(self, request, obj, form, change):
        old_status = None
        if change and obj.pk:
            old_status = Appointment.objects.get(pk=obj.pk).status

        if obj.status == 'rejected' and not obj.rejection_reason.strip():
            raise ValidationError('При отклонении заявки обязательно укажите причину в поле “Причина отклонения”.')

        if obj.status == 'accepted' and not (obj.confirmed_date and obj.confirmed_time):
            raise ValidationError('При одобрении заявки укажите дату и время приёма — это уйдёт в письмо клиенту.')

        if obj.status == 'accepted' and not obj.specialist:
            raise ValidationError('При одобрении заявки укажите специалиста, к которому привязан клиент.')

        super().save_model(request, obj, form, change)

        # Письмо отправляем только если статус реально изменился на "принята"/"отклонена",
        # чтобы не слать письмо повторно при каждом сохранении карточки.
        if obj.status != old_status and obj.status in ('accepted', 'rejected'):
            if send_appointment_status_email(obj):
                self.message_user(request, f'Письмо клиенту ({obj.client_email}) отправлено.', level=messages.SUCCESS)
            elif not obj.client_email:
                self.message_user(request, 'У клиента не указан email — письмо не отправлено.', level=messages.WARNING)