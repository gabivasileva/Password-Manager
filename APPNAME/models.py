from django.db import models
from django.contrib.auth.models import User

class Password(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="owner")
    name = models.CharField(max_length=100)
    password = models.CharField(max_length=200)  # криптиран низ
    email = models.CharField(max_length=200)     # криптиран низ
    logo = models.CharField(max_length=300)

    # нови полета
    url = models.URLField(blank=True)  # може да бъде празно
    created_at = models.DateTimeField(auto_now_add=True)  # създаден на
    updated_at = models.DateTimeField(auto_now=True)      # променен на

    def __str__(self):
        return self.name

    class Meta:
        ordering = ["-id"]