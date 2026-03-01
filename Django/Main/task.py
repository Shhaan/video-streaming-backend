import os
import subprocess
import tempfile
import boto3
from celery import shared_task
from django.conf import settings
from .models import Video

s3 = boto3.client(
    "s3",
    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
    region_name=settings.AWS_S3_REGION_NAME,
)

import json
from datetime import timedelta
from Main.producer import publish

def get_video_duration(input_path):
    command = [
        "ffprobe",
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        input_path
    ]

    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    data = json.loads(result.stdout)

    duration_seconds = float(data["format"]["duration"])
    return duration_seconds
@shared_task(bind=True, max_retries=3)
def process_video_task(self, video_id):
    try:
        video = Video.objects.get(id=video_id)
        
        video.original_video.open()

        with tempfile.NamedTemporaryFile(delete=False) as temp_file:
            temp_file.write(video.original_video.read())
            temp_input_path = temp_file.name

        input_path = temp_input_path 
        duration = get_video_duration(input_path)
        output_dir = f"/tmp/hls_{video_id}"
        os.makedirs(output_dir, exist_ok=True)

        command = [
            "ffmpeg",
            "-i", input_path,

            # 720p
            "-map", "0:v:0",
            "-map", "0:a?",
            "-c:v:0", "libx264",
            "-b:v:0", "3000k",
            "-s:v:0", "1280x720",

            # 480p
            "-map", "0:v:0",
            "-map", "0:a?",
            "-c:v:1", "libx264",
            "-b:v:1", "1500k",
            "-s:v:1", "854x480",

            "-c:a", "aac",

            "-f", "hls",
            "-hls_time", "6",
            "-hls_playlist_type", "vod",
            "-var_stream_map", "v:0,a:0 v:1,a:1",
            "-master_pl_name", "master.m3u8",
            os.path.join(output_dir, "output_%v.m3u8"),
        ]
        subprocess.run(command, check=True)

        # Upload to S3
        bucket = settings.AWS_STORAGE_BUCKET_NAME
        cdn_domain = settings.AWS_CDN_DOMAIN

        s3_prefix = f"videos/{video_id}/"

        for root, dirs, files in os.walk(output_dir):
            for file in files:
                local_path = os.path.join(root, file)
                relative_path = os.path.relpath(local_path, output_dir)
                s3_path = s3_prefix + relative_path

                content_type = (
                    "application/x-mpegURL"
                    if file.endswith(".m3u8")
                    else "video/MP2T"
                )

                s3.upload_file(
                    local_path,
                    bucket,
                    s3_path,
                    ExtraArgs={"ContentType": content_type},
                )
        video.hls_url = f"https://{cdn_domain}/{s3_prefix}master.m3u8" 
        video.status = "ready"
        video.duration_seconds = duration
        video.save()
        try:
            publish("notify_user",{"id":video.pk, "title":video.title, "user":video.user.user_id})
        except Exception as e:
            print(str(e))
    except Exception as exc:
        raise self.retry(exc=exc, countdown=10)