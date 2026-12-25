# Цифровое портфолио школьника

Выполнила: Кумушбаева Камилла, ТОП-202Б
### Этап 1. Согласование проекта ✅
---
### Этап 2. [Генерирование данных](https://github.com/bbl01/Digital-portfolio-OOP/tree/main/data%20for%20analysis) ✅
Данные для анализа были сгенерированы через Deep Research в ChatGPT (Модель - GPT-6).

[Промт](https://github.com/bbl01/Digital-portfolio-OOP/blob/main/data%20for%20analysis/promt_data_for_analysis.txt)


---
### Этап 3. [Анализ данных](https://github.com/bbl01/Digital-portfolio-OOP/blob/main/data%20for%20analysis/analysis.ipynb) ✅
! Так как данные синтетические, они могут не отражать реальные распределения и закономерности. Выводы анализа носят **учебный характер**.

---
### Этап 4. Разработка проекта ⏳
Данные были сгенерированы через Deep Research в ChatGPT (Модель - GPT-6).

[База данных](https://github.com/bbl01/Digital-portfolio-OOP/tree/main/data) | [Промт базы данных](https://github.com/bbl01/Digital-portfolio-OOP/tree/main/data/promt.md)

#### Работа с проектом

1. Впишите в `PERSONAL_DATA.py` ключи из Яндекса.
2. Запуск | Сайт: http://127.0.0.1:8000
```bash
python -m pip install -r requirements.txt
python main.py
```
3. Демо аккаунт для админа

Логин: 
```
admin@example.com 
```
Пароль: 
```
11111111
```


4. ‼️При регистрации сначала заполни профиль (телефон, дата рождения, школа), а потом добавляй направления и достижения

#### Документация
- `main.py` — главный файл. С него запускается сайт, здесь подключаются все разделы.
- `api/` — что происходит, когда человек открывает страницу или нажимает кнопку:
  - `pages.py` — общие страницы: главная с поиском, портфолио, карта школ;
  - `auth.py` — регистрация, вход и выход;
  - `profile.py` — личный кабинет: профиль, направления, достижения;
  - `admin.py` — страница администратора: проверка достижений, новые школы и мероприятия, выдача паролей;
  - `public.py` — выдаёт данные списком (в формате JSON);
  - `depends.py` — общие помощники: кто вошёл и что ему разрешено.
- `models.py` — база данных: какие есть таблицы и как в них загружаются данные из CSV.
- `schemas.py` — правила проверки данных (например, какой длины должно быть название школы).
- `services/geocoder.py` — по названию города находит точку на карте.
- `PERSONAL_DATA.py` — почта и пароль администратора и ключи Яндекса. Не выкладывайте свои настоящие ключи в GitHub.
- `templates/` — как выглядят страницы.
- `static/` — стили (оформление).
- `data/` — исходные таблицы с данными (CSV).
---

### Этап 5. Защита 💀
[Презентация]()

---

<!-- ![](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white) ![](https://img.shields.io/badge/Jupyter-F37626.svg?&style=for-the-badge&logo=Jupyter&logoColor=white) ![](https://img.shields.io/badge/Python-FFD43B?style=for-the-badge&logo=python&logoColor=blue) -->