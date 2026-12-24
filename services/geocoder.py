import requests

from PERSONAL_DATA import YANDEX_GEOCODER_KEY

coordinates = {}


# получить координаты города
def geocode(city):
    # взять из памяти, если уже искали
    if city in coordinates or not YANDEX_GEOCODER_KEY:
        return coordinates.get(city)
    params = {'apikey': YANDEX_GEOCODER_KEY, 'geocode': f'Россия, {city}', 'lang': 'ru_RU', 'format': 'json'}
    try:
        response = requests.get('https://geocode-maps.yandex.ru/v1', params=params, timeout=5)
        # проверить, нет ли ошибки
        response.raise_for_status()
        found = response.json()['response']['GeoObjectCollection']
        # достать точку из ответа
        point = found['featureMember'][0]['GeoObject']['Point']['pos']
    except (requests.RequestException, ValueError, KeyError, IndexError):
        return None
    # поменять местами долготу и широту
    longitude, latitude = point.split()
    coordinates[city] = [float(latitude), float(longitude)]
    return coordinates[city]
