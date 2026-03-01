from rest_framework import serializers
from .models import LocalUser, Video

class LocalUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = LocalUser
        fields = ["email", "name", "user_id"]
class VideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Video
        fields = ["id", "title", "cover_image", "hls_url",'duration_seconds']

class VideoSerializerGetSerializer(serializers.ModelSerializer):
    user = LocalUserSerializer()
    class Meta:
        model = Video
        fields = ["id", "title", "cover_image", "hls_url",'user','duration_seconds']