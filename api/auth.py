from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse
from sqlalchemy import select

from api.depends import redirect, render, sign_in, sign_out
from models import Person, School, get_session
from PERSONAL_DATA import ADMIN_EMAIL, ADMIN_PASSWORD

router = APIRouter(tags=['Вход'])


# открыть страницу входа
@router.get('/login', response_class=HTMLResponse)
def login_page(request: Request, session=Depends(get_session)):
    schools = session.scalars(select(School)).all()
    return render(request, 'login.html', {'schools': schools})


# зарегистрировать школьника
@router.post('/register')
def register(request: Request, full_name: str = Form(''), email: str = Form(''), password: str = Form(''), school_id: str = Form(''), session=Depends(get_session)):
    email = email.lower()
    if session.scalar(select(Person).where(Person.email == email)):
        raise HTTPException(400, 'Эта почта уже занята')
    user = Person(full_name=full_name, email=email, password=password, person_type='school_student', school_id=int(school_id) if school_id else None)
    session.add(user)
    session.commit()
    sign_in(request, user.person_id)
    return redirect('/profile')


# войти на сайт
@router.post('/login')
def login(request: Request, email: str = Form(''), password: str = Form(''), session=Depends(get_session)):
    email = email.lower()
    sign_out(request)

    # проверить, админ ли это
    if (ADMIN_PASSWORD and password == ADMIN_PASSWORD and email == ADMIN_EMAIL.lower()):
        sign_in(request, 'admin')
        return redirect('/admin')

    user = session.scalar(select(Person).where(Person.email == email))
    # людям из csv пароль выдает админ
    if user and user.password and user.password == password:
        sign_in(request, user.person_id)
        return redirect(f'/person/{user.person_id}')
    raise HTTPException(401, 'Неверная почта или пароль')


# выйти с сайта
@router.get('/logout')
def logout(request: Request):
    sign_out(request)
    return redirect('/')
