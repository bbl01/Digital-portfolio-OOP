from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse
from pydantic import ValidationError
from sqlalchemy import select

from api.depends import find, redirect, render, require_admin
from models import (Achievement, ChangeLog, Event, EventType, Person, School, get_session)
from schemas import (EVENT_LEVELS, SCHOOL_TYPES, EventCreate, PasswordCreate, SchoolCreate)

router = APIRouter(prefix='/admin', tags=['Администратор'])


# показать страницу админа
@router.get('', response_class=HTMLResponse)
def admin_page(request: Request, status: str = 'pending', message: str = '', admin=Depends(require_admin), session=Depends(get_session)):
    # выбрать достижения по статусу
    items = session.scalars(
        select(Achievement).where(Achievement.status == status)).all()
    persons = session.scalars(select(Person).order_by(Person.full_name)).all()
    event_types = session.scalars(select(EventType)).all()
    messages = {'school': 'Школа добавлена', 'event': 'Мероприятие добавлено', 'password': 'Пароль выдан'}
    return render(request, 'admin.html', {'items': items, 'persons': persons, 'event_types': event_types, 'school_types': SCHOOL_TYPES, 'levels': EVENT_LEVELS, 'message': messages.get(message)})


# добавить школу
@router.post('/schools')
def add_school(name: str = Form(''), city: str = Form(''), school_type: str = Form(''), admin=Depends(require_admin), session=Depends(get_session)):
    try:
        # проверить поля формы
        form = SchoolCreate(name=name.strip(), city=city.strip(), school_type=school_type)
    except ValidationError:
        raise HTTPException(422, 'Проверьте название, город и тип школы')
    # сравниваю тут, потому что sqlite плохо с русским регистром
    new_school = (form.name.lower(), form.city.lower())
    for school in session.scalars(select(School)).all():
        if (school.name.lower(), school.city.lower()) == new_school:
            raise HTTPException(409, 'Такая школа уже есть')
    # сохранить школу
    session.add(School(**form.model_dump()))
    session.commit()
    return redirect('/admin?message=school')


# добавить мероприятие
@router.post('/events')
def add_event(name: str = Form(''), event_type_id: str = Form(''), event_level: str = Form(''), event_date: str = Form(''), admin=Depends(require_admin), session=Depends(get_session)):
    try:
        form = EventCreate(name=name.strip(), event_type_id=event_type_id, event_level=event_level, event_date=event_date)
    except ValidationError:
        raise HTTPException(422, 'Проверьте поля мероприятия')
    find(session, EventType, form.event_type_id)
    # найти мероприятия на эту дату
    query = select(Event).where(Event.event_date == form.event_date)
    for item in session.scalars(query).all():
        if item.name.lower() == form.name.lower():
            raise HTTPException(409, 'Такое мероприятие уже есть')
    session.add(Event(**form.model_dump()))
    session.commit()
    return redirect('/admin?message=event')


# выдать пароль
@router.post('/password/{person_id}')
def set_password(person_id: int, password: str = Form(''), admin=Depends(require_admin), session=Depends(get_session)):
    try:
        form = PasswordCreate(password=password)
    except ValidationError:
        raise HTTPException(422, 'Пароль должен быть от 6 до 50 символов')
    person = find(session, Person, person_id)
    person.password = form.password
    session.commit()
    return redirect('/admin?message=password')


# проверить достижение
@router.post('/{item_id}')
def review(item_id: int, status: str = Form(), points: str = Form(''), note: str = Form(''), admin=Depends(require_admin), session=Depends(get_session)):
    item = find(session, Achievement, item_id)
    # если статус не поменялся, старый не пишем
    old_status = item.status if item.status != status else None
    item.status = status
    # начислить баллы только за подтвержденное
    item.points_awarded = int(points or 0) if status == 'confirmed' else 0
    # записать в историю
    item.logs.append(ChangeLog(old_status=old_status, new_status=status, actor_role='university', note=note))
    session.commit()
    return redirect(f'/admin?status={status}')
