import aio_pika
import json
from app.core.config import get_settings

setting = get_settings()

async def publish_message(data: dict):
    connection = await aio_pika.connect_robust(setting.RABIT_MQ_URL)
    channel = await connection.channel()

    queue = await channel.declare_queue("video_queue", durable=True)

    await channel.default_exchange.publish(
        aio_pika.Message(
            body=json.dumps(data).encode(),
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        ),
        routing_key=queue.name,
    )

    await connection.close()