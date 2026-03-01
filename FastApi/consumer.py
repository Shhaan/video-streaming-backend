import pika
from app.models.user import Notification,User
from app.db.session import SessionLocal
import json
from app.core.config import get_settings

setting = get_settings()
params = pika.URLParameters(setting.RABIT_MQ_URL)

channels = pika.BlockingConnection(params).channel() 

channels.queue_declare('notify_user', durable=True)

def callback(ch, method, properties, body):
    db = SessionLocal()

    try:
        body = json.loads(body.decode())

        user = db.query(User).filter(User.id == body.get('user')).first()

        if not user:
            print("User not found")
            ch.basic_ack(delivery_tag=method.delivery_tag)
            return

        users = db.query(User).all()

        for i in users:
            notification = Notification(
                message=f"Video {body.get('title')} has uploaded by {user.name}",
                user_id=i.id
            )
            db.add(notification)

        db.commit()

        ch.basic_ack(delivery_tag=method.delivery_tag)

    except Exception as e:
        db.rollback()
        print("Error:", e)

    finally:
        db.close()

channels.basic_consume(queue='notify_user', on_message_callback=callback,auto_ack=False) 
print('start consuming') 
 
channels.start_consuming() 

channels.close()