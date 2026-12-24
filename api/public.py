from fastapi import APIRouter, Depends
from sqlalchemy import select

from models import (Achievement, Event, Person, School, StudyDirection, get_session)
from schemas import (AchievementPublic, DirectionPublic, EventPublic, PersonPublic, SchoolPublic)

router = APIRouter(prefix='/api', tags=['API'])


# отдать людей
@router.get('/persons', response_model=list[PersonPublic])
def get_persons(session=Depends(get_session)):
    return session.scalars(select(Person)).all()


# отдать школы
@router.get('/schools', response_model=list[SchoolPublic])
def get_schools(session=Depends(get_session)):
    return session.scalars(select(School)).all()


# отдать направления
@router.get('/directions', response_model=list[DirectionPublic])
def get_directions(session=Depends(get_session)):
    return session.scalars(select(StudyDirection)).all()


# отдать мероприятия
@router.get('/events', response_model=list[EventPublic])
def get_events(session=Depends(get_session)):
    return session.scalars(select(Event)).all()


# отдать подтвержденные достижения
@router.get('/achievements', response_model=list[AchievementPublic])
def get_achievements(session=Depends(get_session)):
    # оставить только подтвержденные
    query = select(Achievement).where(Achievement.status == 'confirmed')
    return session.scalars(query).all()
