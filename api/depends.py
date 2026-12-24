from fastapi import Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from models import Person, get_session

templates = Jinja2Templates(directory='templates')


# хранить, кто вошел с какого ip
logins = {}


# узнать, кто вошел
def who(request: Request):
    return logins.get(request.client.host)


# запомнить вход
def sign_in(request: Request, user_id):
    logins[request.client.host] = user_id


# забыть вход
def sign_out(request: Request):
    logins.pop(request.client.host, None)


# вывести шаблон
def render(request, name, context, status_code=200):
    user = who(request)
    context['is_admin'] = user == 'admin'
    # передать id только обычному пользователю
    context['user_id'] = None if user == 'admin' else user
    return templates.TemplateResponse(request=request, name=name, context=context, status_code=status_code)


# перейти на другую страницу
def redirect(url):
    # 303 чтобы после формы страница открылась заново
    return RedirectResponse(url, status_code=303)


# найти запись или выдать 404
def find(session, model, key):
    item = session.get(model, key)
    if not item:
        raise HTTPException(404, 'Запись не найдена')
    return item


# получить текущего пользователя
def current_user(request: Request, session=Depends(get_session)):
    user_id = who(request)
    # отсеять админа и гостя
    if isinstance(user_id, int):
        user = session.get(Person, user_id)
        if user:
            return user
    raise HTTPException(401, 'Войдите на сайт')


# проверить, что профиль заполнен
def filled_user(user=Depends(current_user)):
    if not user.filled:
        raise HTTPException(404, 'Сначала заполните свой профиль')
    return user


# пустить только админа
def require_admin(request: Request):
    if who(request) != 'admin':
        raise HTTPException(403, 'Доступ только для администратора')
