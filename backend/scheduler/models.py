from django.db import models

class Provider(models.Model):
    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=30, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    def __str__(self):
        return self.name

class Availability(models.Model):
    provider = models.ForeignKey(Provider, on_delete=models.CASCADE, related_name='availabilities')
    weekday = models.IntegerField(help_text='0=Monday .. 6=Sunday')
    start_time = models.TimeField()
    end_time = models.TimeField()

    class Meta:
        unique_together = ('provider','weekday','start_time','end_time')

    def __str__(self):
        return f'{self.provider.name} - {self.weekday} {self.start_time}-{self.end_time}'

class Appointment(models.Model):
    STATUS = [('pending','pending'),('confirmed','confirmed'),('cancelled','cancelled')]
    provider = models.ForeignKey(Provider, on_delete=models.CASCADE, related_name='appointments')
    customer_name = models.CharField(max_length=200)
    customer_phone = models.CharField(max_length=30)
    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('provider','start_at','end_at')

    def __str__(self):
        return f'Appt {self.id} with {self.provider.name} at {self.start_at}'
