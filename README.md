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

#### Запуск

Впишите в `PERSONAL_DATA.py` ключи из Яндекса.
```bash
python -m pip install -r requirements.txt
python main.py
```
Сайт: http://127.0.0.1:8000

‼️Сначала заполните профиль (телефон, дата рождения, школа) - без этого
направления и достижения не сохраняются.

#### Документация

- main.py - запуск и подключение роутеров.
- api/ - роутеры (pages, auth, profile, admin, public) и общие функции с зависимостями в depends.py.
- schemas.py - модели Pydantic.
- services/geocoder.py - координаты городов.
- PERSONAL_DATA.py - пароль администратора и ключи (в git не попадает, на другом компьютере создайте его заново).
- models.py - база, таблицы и загрузка CSV.
- templates/, static/ - страницы и стили.
- data/*.csv - исходные данные.
---

### Этап 5. Защита 💀

---

<!-- ![](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white) ![](https://img.shields.io/badge/Jupyter-F37626.svg?&style=for-the-badge&logo=Jupyter&logoColor=white) ![](https://img.shields.io/badge/Python-FFD43B?style=for-the-badge&logo=python&logoColor=blue) -->