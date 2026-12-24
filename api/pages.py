from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy import select

from api.depends import find, render, who
from models import Person, School, get_session
from PERSONAL_DATA import YANDEX_MAPS_KEY
from services.geocoder import geocode

router = APIRouter(tags=['Страницы'])


# показать главную и искать по имени
@router.get('/', response_class=HTMLResponse)
def index(request: Request, search: str = '', session=Depends(get_session)):
    query = select(Person).order_by(Person.full_name)
    persons = []
    # sqlite не умеет менять регистр русских букв
    for person in session.scalars(query).all():
        if search.lower() in person.full_name.lower():
            persons.append(person)
    return render(request, 'index.html', {'persons': persons, 'search': search})


# открыть портфолио
@router.get('/person/{person_id}', response_class=HTMLResponse)
def person_page(request: Request, person_id: int, session=Depends(get_session)):
    person = find(session, Person, person_id)
    # проверить, чья это страница
    owner = who(request) == person_id
    admin = who(request) == 'admin'
    achievements = []
    for item in person.achievements:
        # чужим показываем только подтвержденные
        if owner or admin or item.status == 'confirmed':
            achievements.append(item)

    # собрать ссылку на страницу
    link = str(request.url_for('person_page', person_id=person_id))
    # получить qr-код
    qr = ('https://api.qrserver.com/v1/create-qr-code/'f'?size=200x200&data={link}')
    return render(request, 'person.html', {'person': person, 'achievements': achievements, 'owner': owner, 'qr': qr})


# показать школы на карте
@router.get('/map', response_class=HTMLResponse)
def map_page(request: Request, session=Depends(get_session)):
    cities = {}
    for school in session.scalars(select(School)).all():
        # сгруппировать школы по городам
        cities.setdefault(school.city, []).append(school.name)
    points = []
    for city, names in cities.items():
        position = geocode(city)
        if position:
            # добавить отметку на карту
            points.append([position, city, '<br>'.join(names)])
    return render(request, 'map.html', {
        'points': points, 'key': YANDEX_MAPS_KEY})
