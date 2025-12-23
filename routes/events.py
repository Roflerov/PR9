from fastapi import APIRouter, HTTPException, status
from typing import List
from models.events import Event, EventUpdate
from models.users import User
from beanie import PydanticObjectId

event_router = APIRouter(
    tags=["Events"]
)


# Все события
@event_router.get("/", response_model=List[Event])
async def retrieve_all_events() -> List[Event]:
    events = await Event.find_all().to_list()
    return events


# События пользователя
@event_router.get("/my/{user_id}", response_model=List[Event])
async def retrieve_my_events(user_id: str) -> List[Event]:
    events = await Event.find(Event.user_id == user_id).to_list()
    return events


# Одно событие по ID
@event_router.get("/{id}", response_model=Event)
async def retrieve_event(id: PydanticObjectId) -> Event:
    event = await Event.get(id)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Событие не найдено"
        )
    return event


# Создать событие
@event_router.post("/new/{user_id}")
async def create_event(user_id: str, new_event: Event) -> dict:
    user = await User.get(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    new_event.user_id = user_id
    await new_event.create()
    
    # Добавляем в список событий пользователя
    user.events.append(str(new_event.id))
    await user.save()
    
    return {
        "message": "Событие создано",
        "event_id": str(new_event.id),
        "user_id": user_id
    }


# Обновить событие
@event_router.put("/edit/{id}/{user_id}", response_model=Event)
async def update_event(id: PydanticObjectId, user_id: str, new_data: EventUpdate) -> Event:
    event = await Event.get(id)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Событие не найдено"
        )
    
    if event.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Не ваше событие"
        )
    
    update_data = new_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(event, key, value)
    
    await event.save()
    return event


# Удалить событие
@event_router.delete("/delete/{id}/{user_id}")
async def delete_event(id: PydanticObjectId, user_id: str) -> dict:
    event = await Event.get(id)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Событие не найдено"
        )
    
    if event.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Не ваше событие"
        )
    
    # Удаляем из списка пользователя
    user = await User.get(user_id)
    if user:
        user.events = [e for e in user.events if e != str(id)]
        await user.save()
    
    await event.delete()
    return {"message": "Событие удалено"}


# Удалить все события пользователя
@event_router.delete("/user/{user_id}")
async def delete_all_user_events(user_id: str) -> dict:
    user = await User.get(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    # Удаляем все события пользователя
    deleted_count = 0
    for event_id in user.events:
        event = await Event.get(event_id)
        if event:
            await event.delete()
            deleted_count += 1
    
    # Очищаем список у пользователя
    user.events = []
    await user.save()
    
    return {
        "message": f"Удалено {deleted_count} событий",
        "deleted_count": deleted_count
    }