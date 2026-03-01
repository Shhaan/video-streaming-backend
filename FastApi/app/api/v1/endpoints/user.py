from fastapi import APIRouter  , Depends, status
from app.core.config import get_settings
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.auth import UserSchema
from app.utils.response import GetResponse
from app.models.user import User,Notification
from sqlalchemy.exc import IntegrityError, SQLAlchemyError 
from app.utils.hash_password import  hash_password
from fastapi import Response, status,Depends
from sqlalchemy.exc import IntegrityError, SQLAlchemyError 
from app.core.security import  get_current_user
from app.schemas.auth import UserSchemaRetrive,NotificationRetrive
from app.producer.auth import publish_message
router = APIRouter()

settings = get_settings()



@router.post("/create-user/")
async def create_user(
    response: Response,
    data: UserSchema = Depends(UserSchema.as_form),
    db: Session = Depends(get_db)
):
    try:
        new_user = User(
            email=data.email,
            hashed_password=hash_password(data.password),
            name=data.name or ''
        )

        db.add(new_user)
        db.commit()

        response.status_code = status.HTTP_201_CREATED

        await publish_message({"email": new_user.email, "name": new_user.name, "id": new_user.id,'type': 'user_created'})
        return GetResponse(
            message="User Created Successfully",
            data={"email": new_user.email,'name': new_user.name, "id": new_user.id}
        )

    except IntegrityError:
        db.rollback()
        response.status_code = status.HTTP_409_CONFLICT
        return GetResponse(
            error=True,
            message="Email already Registered "
        )

    except ValueError as e:
        db.rollback()
        response.status_code = status.HTTP_400_BAD_REQUEST
        return GetResponse(
            error=True,
            message=str(e)
        )

    except SQLAlchemyError:
        db.rollback()
        response.status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
        return GetResponse(
            error=True,
            message="Database error"
        )

    except Exception:
        db.rollback()
        response.status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
        return GetResponse(
            error=True,
            message="Unexpected server error"
        )

@router.get('/get-users/',response_model=UserSchemaRetrive)
def get_user_detail(user=Depends(get_current_user)):
    return user

@router.get('/notification/',response_model=list[NotificationRetrive])
def get_notification(user=Depends(get_current_user),db:Session =Depends(get_db)):
    notification = db.query(Notification).all()
    return notification
    
@router.patch('/notification/{notification_id}/')
def get_notification(notification_id:int,user=Depends(get_current_user),db:Session =Depends(get_db)):
    notification = db.query(Notification).filter_by(id=notification_id,user_id=user.id).first()
    if not notification:
        return GetResponse(data='No notification found',error=True,status=400)
        
    notification.is_read    = True
    db.commit()
    db.refresh(notification)
    return notification
    

@router.get('/notification/count/')
def get_notification_count(user=Depends(get_current_user),db:Session=Depends(get_db)):
    notification = db.query(Notification).filter_by(user_id=user.id,is_read=False).count()
    return notification
