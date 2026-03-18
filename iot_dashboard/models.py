from django.db import models

class Asset(models.Model):
    name = models.CharField(max_length=100)
    machine_id = models.CharField(max_length=50, unique=True)
    model = models.CharField(max_length=100, blank=True)
    installation_date = models.DateField(null=True, blank=True)
    location = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"{self.name} ({self.machine_id})"

class Telemetry(models.Model):
    asset = models.ForeignKey(Asset, on_delete=models.CASCADE, related_name='telemetry')
    timestamp = models.DateTimeField(auto_now_add=True)
    temperature = models.FloatField()
    vibration = models.FloatField()
    pressure = models.FloatField(default=0.0)

    class Meta:
        ordering = ['-timestamp']

class Alert(models.Model):
    SEVERITY_CHOICES = [
        ('Low', 'Low'),
        ('High', 'High'),
    ]
    asset = models.ForeignKey(Asset, on_delete=models.CASCADE, related_name='alerts')
    timestamp = models.DateTimeField(auto_now_add=True)
    severity = models.CharField(max_length=10, choices=SEVERITY_CHOICES)
    message = models.TextField()
    resolved = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.severity} Alert for {self.asset.name}"
