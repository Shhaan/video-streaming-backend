from django.db import models

# Create your models here.

class LocalUser(models.Model):
    email = models.EmailField()
    name = models.CharField(max_length=255, blank=True, null=True)
    user_id = models.IntegerField(unique=True)
    def __str__(self):
        return self.email
    @property
    def is_authenticated(self):
        return True
class Video(models.Model):
    title = models.CharField(max_length=255)
    original_video = models.FileField(upload_to="uploads/")
    cover_image = models.ImageField(upload_to="covers/")
    description = models.TextField(blank=True, null=True)
    hls_url = models.URLField(null=True, blank=True)
    status = models.CharField(max_length=20, default="processing")
    user = models.ForeignKey(LocalUser, on_delete=models.CASCADE)
    duration_seconds = models.IntegerField(null=True, blank=True)