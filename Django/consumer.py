import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

import pika,json
from Main.models import LocalUser

from django.conf import settings
RABBIT_URL =  settings.RABIT_MQ_URL 

params = pika.URLParameters(RABBIT_URL)

channels = pika.BlockingConnection(params).channel()


channels.queue_declare('video_queue', durable=True)

def callback(ch, method, properties, body):
    message = json.loads(body.decode())
    print("Received message:", message)
    if message.get('type') == 'user_created':
        LocalUser.objects.update_or_create(
                user_id=message.get("id"),
                defaults={
                    "email": message.get("email"),
                    "name": message.get("name", "")
                }
            )
    ch.basic_ack(delivery_tag=method.delivery_tag)

channels.basic_consume(queue='video_queue', on_message_callback=callback,auto_ack=False)  
 
channels.start_consuming() 

channels.close()