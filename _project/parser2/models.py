from django.db import models
from django.utils import timezone
from django.contrib.postgres.fields import ArrayField
from django.db.models import JSONField

class Link(models.Model):
    query = models.CharField(max_length=255)
    status = models.CharField(max_length=20, default='New')
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.query


class Place(models.Model):
    url = models.CharField(max_length=500)
    full_name = models.CharField(max_length=500, null=True)
    color = models.CharField(max_length=100, null=True)
    memory = models.CharField(max_length=100, null=True)
    manufacturer = models.CharField(max_length=100, null=True)
    price = models.CharField(max_length=50, null=True)
    sale_price = models.CharField(max_length=50, null=True)
    images = ArrayField(models.CharField(max_length=500), default=list)
    sku = models.CharField(max_length=100, null=True)
    reviews_count = models.CharField(max_length=100, null=True)
    screen_diagonal = models.CharField(max_length=50, null=True)
    screen_resolution = models.CharField(max_length=50, null=True)
    specifications = JSONField(default=dict)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.full_name or "Place"
