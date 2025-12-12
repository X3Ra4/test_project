from django.db import models


class Link(models.Model):
    link = models.URLField(max_length=1000)
    status = models.CharField(max_length=50, default='New')
    category = models.CharField(max_length=200, null=True, blank=True)
    keyword = models.CharField(max_length=200, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.link


class Place(models.Model):
    link = models.URLField()
    full_name = models.CharField(max_length=500, null=True, blank=True)
    color = models.CharField(max_length=100, null=True, blank=True)
    memory = models.CharField(max_length=100, null=True, blank=True)
    manufacturer = models.CharField(max_length=100, null=True, blank=True)
    price = models.IntegerField(null=True, blank=True)
    sale_price = models.IntegerField(null=True, blank=True)
    images = models.JSONField(null=True, blank=True)
    sku = models.CharField(max_length=100, null=True, blank=True)
    reviews_count = models.IntegerField(null=True, blank=True)
    screen_diagonal = models.CharField(max_length=50, null=True, blank=True)
    screen_resolution = models.CharField(max_length=50, null=True, blank=True)
    specifications = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name or "Place"
