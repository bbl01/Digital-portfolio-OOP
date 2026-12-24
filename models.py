import csv
import datetime

from sqlalchemy import (Boolean, Column, Date, DateTime, ForeignKey, Integer, String, UniqueConstraint, create_engine, event, select)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

engine = create_engine('sqlite:///data/portfolio.db', connect_args={'check_same_thread': False})
Session = sessionmaker(bind=engine)
Base = declarative_base()


# открыть сессию на один запрос
def get_session():
    with Session() as session:
        yield session


# включить внешние ключи
@event.listens_for(engine, 'connect')
def enable_foreign_keys(connection, record):
    connection.execute('PRAGMA foreign_keys = ON')


class School(Base):
    __tablename__ = 'school'
    school_id = Column(Integer, primary_key=True)
    name = Column(String)
    city = Column(String)
    school_type = Column(String)


class StudyDirection(Base):
    __tablename__ = 'study_direction'
    direction_id = Column(Integer, primary_key=True)
    code = Column(String)
    name = Column(String)
    institute = Column(String)
    degree_level = Column(String)


class Person(Base):
    __tablename__ = 'person'
    person_id = Column(Integer, primary_key=True)
    full_name = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True)
    phone = Column(String, unique=True)
    birth_date = Column(Date)
    person_type = Column(String)
    school_id = Column(ForeignKey('school.school_id'))
    registration_date = Column(Date, default=datetime.date.today)
    password = Column(String)

    school = relationship(School)
    achievements = relationship('Achievement', back_populates='person')
    # связать направления по приоритету
    interests = relationship('Interest', order_by='Interest.priority', cascade='all, delete-orphan')

    # посчитать баллы подтвержденные
    @property
    def points(self):
        # сложить баллы
        return sum(item.points_awarded for item in self.achievements
                   if item.status == 'confirmed')

    # проверить, заполнен ли профиль
    @property
    def filled(self):
        return bool(self.phone and self.birth_date and self.school_id)

    # получить название школы
    @property
    def school_name(self):
        return self.school.name if self.school else None


class Interest(Base):
    __tablename__ = 'person_direction_interest'
    # запретить одинаковый приоритет
    __table_args__ = (UniqueConstraint('person_id', 'priority'),)
    person_id = Column(ForeignKey('person.person_id'), primary_key=True)
    direction_id = Column(ForeignKey('study_direction.direction_id'), primary_key=True)
    priority = Column(Integer)

    direction = relationship(StudyDirection)


class Kind(Base):
    __tablename__ = 'achievement_kind'
    kind_id = Column(Integer, primary_key=True)
    name = Column(String)
    category = Column(String)
    base_points = Column(Integer)
    valid_from = Column(Date)


class EventType(Base):
    __tablename__ = 'event_type'
    event_type_id = Column(Integer, primary_key=True)
    name = Column(String)
    event_format = Column(String)
    description = Column(String)
    is_team = Column(Boolean)
    is_individual = Column(Boolean)
    prize_places = Column(Integer)
    duration_days = Column(Integer)


class Event(Base):
    __tablename__ = 'event'
    event_id = Column(Integer, primary_key=True)
    name = Column(String)
    event_type_id = Column(ForeignKey('event_type.event_type_id'))
    event_level = Column(String)
    event_date = Column(Date)


# связать достижения и направления (многие ко многим)
class AchievementDirection(Base):
    __tablename__ = 'achievement_direction'
    achievement_id = Column(ForeignKey('achievement.achievement_id'), primary_key=True)
    direction_id = Column(ForeignKey('study_direction.direction_id'), primary_key=True)


class Achievement(Base):
    __tablename__ = 'achievement'
    achievement_id = Column(Integer, primary_key=True)
    person_id = Column(ForeignKey('person.person_id'))
    kind_id = Column(ForeignKey('achievement_kind.kind_id'), nullable=False)
    event_id = Column(ForeignKey('event.event_id'))
    achieved_date = Column(Date, nullable=False)
    place = Column(Integer)
    points_awarded = Column(Integer, default=0)
    status = Column(String, default='pending')
    created_at = Column(DateTime, default=datetime.datetime.now)

    person = relationship(Person, back_populates='achievements')
    kind = relationship(Kind)
    event = relationship(Event)
    # получить направления через таблицу связи
    directions = relationship(StudyDirection, secondary='achievement_direction')
    # удалять историю вместе с достижением
    logs = relationship('ChangeLog', order_by='ChangeLog.log_id', cascade='all, delete-orphan')

    # взять год
    @property
    def year(self):
        return self.achieved_date.year

    # получить вид достижения
    @property
    def kind_name(self):
        return self.kind.name

    # получить название мероприятия
    @property
    def event_name(self):
        return self.event.name if self.event else None


class ChangeLog(Base):
    __tablename__ = 'change_log'
    log_id = Column(Integer, primary_key=True)
    achievement_id = Column(ForeignKey('achievement.achievement_id'))
    old_status = Column(String)
    new_status = Column(String)
    changed_at = Column(DateTime, default=datetime.datetime.now)
    actor_role = Column(String)
    note = Column(String)


# перевести текст из csv в нужный тип
def convert(value, column):
    if value == '':
        return None
    # узнать тип колонки
    kind = column.type.python_type
    if kind is int:
        return int(value)
    if kind is bool:
        return value == 'true'
    if kind in (datetime.date, datetime.datetime):
        # перевести строку в дату
        return kind.fromisoformat(value)
    return value


# прочитать csv в список словарей
def read_csv(table):
    with open(f'data/{table.name}.csv', encoding='utf-8-sig') as file:
        reader = csv.DictReader(file)
        rows = []
        for line in reader:
            row = {}
            # перевести каждое значение строки
            for name, value in line.items():
                row[name] = convert(value, table.columns[name])
            rows.append(row)
    return rows


# создать базу и заполнить один раз
def load_csv():
    # создать таблицы
    Base.metadata.create_all(engine)
    with Session() as session:
        # не загружать второй раз
        if session.scalar(select(School).limit(1)):
            return
        # сначала таблицы, на которые есть ссылки
        for table in Base.metadata.sorted_tables:
            # вставить строки в таблицу
            session.execute(table.insert(), read_csv(table))
        session.commit()
