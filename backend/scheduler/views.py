import json, datetime, pytz
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view
from .models import Provider, Availability, Appointment
from .serializers import ProviderSerializer, AppointmentSerializer
from django.conf import settings
from twilio.twiml.voice_response import VoiceResponse, Gather
from twilio.rest import Client

@api_view(['GET'])
def providers_list(request):
    qs = Provider.objects.all()
    return JsonResponse(ProviderSerializer(qs, many=True).data, safe=False)

@api_view(['GET'])
def provider_avail(request, provider_id):
    p = Provider.objects.get(id=provider_id)
    return JsonResponse(ProviderSerializer(p).data, safe=False)

@api_view(['GET'])
def appointments_list(request):
    qs = Appointment.objects.all().order_by('-start_at')[:100]
    return JsonResponse(AppointmentSerializer(qs, many=True).data, safe=False)

@csrf_exempt
def voice_webhook(request):
    # Twilio webhook when customer calls the scheduling number.
    resp = VoiceResponse()
    gather = Gather(input='speech dtmf', timeout=5, action='/api/scheduler/gather/', method='POST')
    gather.say('Welcome to Smart Scheduler. Please say the provider name and preferred day and time to book an appointment. You can also press keys to navigate.')
    resp.append(gather)
    resp.say('We did not receive any input. Goodbye.')
    return HttpResponse(str(resp), content_type='text/xml')

@csrf_exempt
def gather(request):
    # Twilio posts SpeechResult / Digits here.
    speech = request.POST.get('SpeechResult','').strip()
    digits = request.POST.get('Digits','').strip()
    from_number = request.POST.get('From','')
    # Very simple parser: try to detect provider name and a day/time expression (rudimentary)
    provider = None
    for p in Provider.objects.all():
        if p.name.lower() in speech.lower():
            provider = p
            break
    # naive attempt to extract a number for day offset or time hour
    import re
    m = re.search(r'(\d{1,2})', speech)
    hour = None
    if m:
        hour = int(m.group(1))
    if not provider:
        resp = VoiceResponse()
        gather = Gather(input='speech dtmf', timeout=5, action='/api/scheduler/gather/', method='POST')
        gather.say('Which provider would you like to see? Please say the full name.')
        resp.append(gather)
        return HttpResponse(str(resp), content_type='text/xml')

    # propose a slot: find next available slot today at hour if provided
    now = datetime.datetime.utcnow().replace(tzinfo=pytz.UTC)
    proposed_start = now + datetime.timedelta(days=1)
    proposed_end = proposed_start + datetime.timedelta(minutes=30)
    # create tentative appointment
    appt = Appointment.objects.create(provider=provider, customer_name='Caller', customer_phone=from_number, start_at=proposed_start, end_at=proposed_end, status='pending')
    resp = VoiceResponse()
    gather = Gather(input='speech dtmf', timeout=5, num_digits=1, action='/api/scheduler/confirm/', method='POST')
    gather.say(f'We propose an appointment with {provider.name} on {proposed_start.strftime("%Y-%m-%d at %H:%M")} UTC. Press 1 or say yes to confirm, press 2 or say no to cancel.')
    resp.append(gather)
    return HttpResponse(str(resp), content_type='text/xml')

@csrf_exempt
def confirm(request):
    digits = request.POST.get('Digits','').strip()
    speech = request.POST.get('SpeechResult','').strip().lower()
    from_number = request.POST.get('From','')
    appt = Appointment.objects.filter(customer_phone=from_number, status='pending').order_by('-created_at').first()
    resp = VoiceResponse()
    affirmative = digits == '1' or 'yes' in speech or 'confirm' in speech
    if appt and affirmative:
        appt.status = 'confirmed'
        appt.save()
        # send SMS confirmation
        if settings.TWILIO_ACCOUNT_SID and settings.TWILIO_AUTH_TOKEN and settings.TWILIO_PHONE_NUMBER:
            try:
                client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
                client.messages.create(body=f'Your appointment {appt.id} with {appt.provider.name} is confirmed for {appt.start_at}.', to=from_number, from_=settings.TWILIO_PHONE_NUMBER)
            except Exception:
                pass
        resp.say('Your appointment is confirmed. Goodbye.')
    else:
        if appt:
            appt.status = 'cancelled'
            appt.save()
        resp.say('Your appointment was cancelled. Goodbye.')
    return HttpResponse(str(resp), content_type='text/xml')

@api_view(['POST'])
def api_book(request):
    # Book appointment via API: expects provider_id, customer_name, customer_phone, start_at (ISO)
    data = json.loads(request.body.decode('utf-8'))
    pid = data.get('provider_id')
    name = data.get('customer_name')
    phone = data.get('customer_phone')
    start_at = data.get('start_at')
    duration_min = data.get('duration_min', 30)
    provider = Provider.objects.get(id=pid)
    from django.utils.dateparse import parse_datetime
    start = parse_datetime(start_at)
    end = start + datetime.timedelta(minutes=duration_min)
    # basic conflict check
    overlap = Appointment.objects.filter(provider=provider, start_at__lt=end, end_at__gt=start, status__in=['pending','confirmed']).exists()
    if overlap:
        return JsonResponse({'error':'conflict'}, status=400)
    appt = Appointment.objects.create(provider=provider, customer_name=name, customer_phone=phone, start_at=start, end_at=end, status='confirmed')
    # optionally trigger SMS/phone via Twilio
    return JsonResponse({'id': appt.id, 'status': appt.status})
