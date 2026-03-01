from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from django.conf import settings 
from .producer import publish
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser
from .models import Video
from .task import process_video_task
from .serializer import VideoSerializer,VideoSerializerGetSerializer
from rest_framework.pagination import PageNumberPagination
from rest_framework import status

class VideoUploadAPIView(APIView):
    parser_classes = [MultiPartParser]

    def post(self, request):
        file = request.data.get("video")    
        if not file:
            return Response({"error": "No video file provided"}, status=400) 
        if not request.data.get("title"):
            return Response({"error": "No title provided"}, status=400)
        if not request.data.get("cover_image"):
            return Response({"error": "No cover image provided"}, status=400)
        
        video = Video.objects.create(
            title=request.data.get("title"),
            original_video=file,
            cover_image=request.data.get("cover_image"),
            user=request.user,
            description=request.data.get("description", "")
        ) 
        process_video_task.delay(video.id)

        return Response({"message": "Processing started"})


class VideoPagination(PageNumberPagination):
    page_size = 6
    page_size_query_param = "page_size"
    max_page_size = 50


class GetVideoAPIView(APIView):

    def get(self, request):
        video_id = request.GET.get("id")
        exclude_id = request.GET.get("exclude_id")

        if video_id:
            try:
                video = Video.objects.get(id=video_id)
                serializer = VideoSerializerGetSerializer(video)
                return Response(serializer.data)
            except Video.DoesNotExist:
                return Response(
                    {"error": "Video not found"},
                    status=status.HTTP_404_NOT_FOUND
                )

        queryset = Video.objects.filter(hls_url__isnull=False)

        if exclude_id:
            queryset = queryset.exclude(id=exclude_id)[:6]
             
            serializer = VideoSerializer(queryset,many=True)
            return Response(serializer.data)

        paginator = VideoPagination()
        page = paginator.paginate_queryset(queryset, request)

        serializer = VideoSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)