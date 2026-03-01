import pika
import json
import os
from django.conf import settings
RABBIT_URL =  settings.RABIT_MQ_URL 
def publish(method, body):
    params = pika.URLParameters(RABBIT_URL)
    params.heartbeat = 30  

    connection = pika.BlockingConnection(params)
    channel = connection.channel()

    channel.queue_declare(queue='notify_user', durable=True)

    properties = pika.BasicProperties(
        content_type='application/json',
        headers={'method': method},
        delivery_mode=2   
    )

    channel.basic_publish(
        exchange='',
        routing_key='notify_user',
        body=json.dumps(body),
        properties=properties
    )

    connection.close()