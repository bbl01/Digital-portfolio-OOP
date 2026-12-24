import datetime

from pydantic import BaseModel, Field, model_validator


SCHOOL_TYPES = {'school': 'Школа', 'lyceum': 'Лицей', 'gymnasium': 'Гимназия', 'college': 'Колледж'}
EVENT_LEVELS = ['районный', 'городской', 'региональный', 'всероссийский','международный']


class SchoolCreate(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    city: str = Field(min_length=2, max_length=50)
    school_type: str

    # проверить тип школы
    @model_validator(mode='after')
    def check_type(self):
        if self.school_type not in SCHOOL_TYPES:
            raise ValueError('Неизвестный тип школы')
        return self


class EventCreate(BaseModel):
    name: str = Field(min_length=5, max_length=150)
    event_type_id: int = Field(gt=0)
    event_level: str
    event_date: datetime.date

    # проверить уровень мероприятия
    @model_validator(mode='after')
    def check_level(self):
        if self.event_level not in EVENT_LEVELS:
            raise ValueError('Неизвестный уровень мероприятия')
        return self


class PasswordCreate(BaseModel):
    password: str = Field(min_length=6, max_length=50)


class PersonPublic(BaseModel):
    person_id: int
    full_name: str
    school_name: str | None
    points: int


class SchoolPublic(BaseModel):
    school_id: int
    name: str
    city: str


class DirectionPublic(BaseModel):
    direction_id: int
    code: str
    name: str


class EventPublic(BaseModel):
    event_id: int
    name: str
    event_level: str
    event_date: datetime.date


class AchievementPublic(BaseModel):
    achievement_id: int
    person_id: int
    kind_name: str
    event_name: str | None
    achieved_date: datetime.date
    points_awarded: int
