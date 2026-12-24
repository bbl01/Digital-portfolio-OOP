import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles

from api.admin import router as admin_router
from api.auth import router as auth_router
from api.depends import render
from api.pages import router as pages_router
from api.profile import router as profile_router
from api.public import router as public_router
from models import load_csv


load_csv()

app = FastAPI(title='Цифровое портфолио УУНиТ')
# подключить папку со стилями
app.mount('/static', StaticFiles(directory='static'), name='static')
app.include_router(pages_router)
app.include_router(auth_router)
app.include_router(profile_router)
app.include_router(admin_router)
app.include_router(public_router)


# показать страницу ошибки
@app.exception_handler(HTTPException)
def http_error(request: Request, error: HTTPException):
    context = {'code': error.status_code, 'text': error.detail}
    return render(request, 'error.html', context, error.status_code)


# запустить сервер
if __name__ == '__main__':
    uvicorn.run(app, host='127.0.0.1', port=8000)
