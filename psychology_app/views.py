from django.shortcuts import redirect, render, get_object_or_404
from .models import Service, MainPageSettings, Appointment, Specialist, AboutUs

def home(request):
    main_settings = MainPageSettings.objects.first()
    services = Service.objects.filter(is_active=True)
    specialists = Specialist.objects.filter(is_active=True)
    about_us = AboutUs.objects.first()
    context = {
        'main_settings': main_settings,
        'services': services,
        'specialists': specialists,
        'about_us': about_us,
    }
    return render(request, 'psychology_app/home.html', context)


def submit_application(request):
    if request.method == 'POST':
        service_id = request.POST.get('service_id')
        service = get_object_or_404(Service, id=service_id)

        preferred_date = request.POST.get('preferred_date') or None

        Appointment.objects.create(
            client_name=request.POST.get('client_name', ''),
            client_email=request.POST.get('client_email', ''),
            client_phone=request.POST.get('client_phone', ''),
            service=service,
            preferred_date=preferred_date,
            message=request.POST.get('message', ''),
            status='pending',  # сразу ставим «На рассмотрении»
        )
        return redirect('home')
    return redirect('home')
