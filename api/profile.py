import datetime

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse
from sqlalchemy import select

from api.depends import current_user, filled_user, find, redirect, render
from models import (Achievement, ChangeLog, Event, Interest, Kind, Person, School, StudyDirection, get_session)

router = APIRouter(tags=['Личный кабинет'])


# открыть личный кабинет
@router.get('/profile', response_class=HTMLResponse)
def profile_page(request: Request, user=Depends(current_user), session=Depends(get_session)):
    chosen = {}
    for interest in user.interests:
        # запомнить выбранное по приоритетам
        chosen[interest.priority] = interest.direction_id
    return render(request, 'profile.html', {
        'user': user, 'chosen': chosen, 'today': datetime.date.today(),
        'schools': session.scalars(select(School)).all(),
        'directions': session.scalars(select(StudyDirection)).all(),
        'kinds': session.scalars(select(Kind)).all(),
        'events': session.scalars(select(Event)).all()})


# сохранить профиль
@router.post('/profile')
def save_profile(full_name: str = Form(''), phone: str = Form(''), birth_date: str = Form(''), school_id: str = Form(''), user=Depends(current_user), session=Depends(get_session)):
    # найти такой телефон у другого
    query = select(Person).where(Person.phone == phone, Person.person_id != user.person_id)
    if phone and session.scalar(query):
        raise HTTPException(400, 'Этот телефон уже занят')
    user.full_name = full_name
    user.phone = phone or None
    user.school_id = int(school_id) if school_id else None
    user.birth_date = None
    if birth_date:
        user.birth_date = datetime.date.fromisoformat(birth_date)
    session.commit()
    return redirect('/profile')


# сохранить направления
@router.post('/directions')
def save_directions(direction: list[str] = Form([]), user=Depends(filled_user), session=Depends(get_session)):
    # убрать пустые поля
    selected = [value for value in direction if value]
    # проверить на повторы
    if len(selected) != len(set(selected)):
        raise HTTPException(400, 'Направления не должны повторяться')
    user.interests.clear()
    # сначала удалить старые
    session.flush()
    # пронумеровать первые пять
    for priority, value in enumerate(direction[:5], start=1):
        if value:
            user.interests.append(
                Interest(direction_id=int(value), priority=priority))
    session.commit()
    return redirect('/profile')


# добавить достижение
@router.post('/achievements')
def add_achievement(kind_id: int = Form(), event_id: str = Form(''), achieved_date: str = Form(''), place: str = Form(''), direction_ids: list[int] = Form([]), user=Depends(filled_user), session=Depends(get_session)):
    achieved = None
    if achieved_date:
        achieved = datetime.date.fromisoformat(achieved_date)
    # если есть мероприятие, берем его дату
    if event_id:
        achieved = find(session, Event, int(event_id)).event_date
    if not achieved:
        raise HTTPException(400, 'Укажите дату или выберите мероприятие')
    if achieved > datetime.date.today():
        raise HTTPException(400, 'Эта дата ещё не наступила')
    # собрать новое достижение
    item = Achievement(person_id=user.person_id, kind_id=kind_id, achieved_date=achieved, event_id=int(event_id) if event_id else None, place=int(place) if place else None)
    # найти отмеченные направления
    query = select(StudyDirection).where(
        StudyDirection.direction_id.in_(direction_ids))
    item.directions = session.scalars(query).all()
    item.logs.append(ChangeLog(new_status='pending', actor_role='user'))
    session.add(item)
    session.commit()
    return redirect('/profile')


# удалить достижение
@router.post('/achievements/{item_id}/delete')
def delete_achievement(item_id: int, user=Depends(current_user), session=Depends(get_session)):
    item = find(session, Achievement, item_id)
    # не дать удалить чужое
    if item.person_id != user.person_id:
        raise HTTPException(403, 'Это чужое достижение')
    session.delete(item)
    session.commit()
    return redirect(f'/person/{user.person_id}')
