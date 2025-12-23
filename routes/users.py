from fastapi import APIRouter, HTTPException, status
from models.users import User, UserSignIn, UserSignUp
from models.events import Event

user_router = APIRouter(
    tags=["User"]
)


# Регистрация
@user_router.post("/signup")
async def sign_new_user(user_data: UserSignUp) -> dict:
    existing_user = await User.find_one(User.email == user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Пользователь уже существует"
        )
    
    new_user = User(
        email=user_data.email,
        password=user_data.password,
        events=[]
    )
    await new_user.create()
    
    return {
        "message": "Пользователь зарегистрирован",
        "user_id": str(new_user.id),
        "email": new_user.email
    }


# Вход
@user_router.post("/signin")
async def sign_user_in(user_data: UserSignIn) -> dict:
    user = await User.find_one(User.email == user_data.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    if user.password != user_data.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный пароль"
        )
    
    return {
        "message": "Вход выполнен",
        "user_id": str(user.id),
        "email": user.email
    }


# События пользователя
@user_router.get("/{user_id}/events")
async def get_user_events(user_id: str):
    user = await User.get(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    events = []
    for event_id in user.events:
        event = await Event.get(event_id)
        if event:
            events.append(event)
    
    return {
        "user_id": user_id,
        "email": user.email,
        "events": events,
        "event_count": len(events)
    }


# Все пользователи
@user_router.get("/")
async def get_all_users():
    users = await User.find_all().to_list()
    return users


# Один пользователь
@user_router.get("/{user_id}")
async def get_user(user_id: str):
    user = await User.get(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    return user


# Удалить пользователя
@user_router.delete("/{user_id}")
async def delete_user(user_id: str):
    user = await User.get(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    # Удаляем все события пользователя
    for event_id in user.events:
        event = await Event.get(event_id)
        if event:
            await event.delete()
    
    await user.delete()
    return {
        "message": "Пользователь удалён",
        "deleted_events": len(user.events)
    }