import pytest
import requests
import constants as const
from faker import Faker
import utils.data_generator as data_gener
from custom_requester.custom_requester import CustomRequester

faker = Faker()

#Сессия авторизации
@pytest.fixture(scope="session")
def auth_session():
    session = requests.Session()
    session.headers.update(const.HEADERS)

    response = requests.post(f"{const.BASE_URL}/auth",
                             headers=const.HEADERS,
                             json=const.AUTH_DATA)

    assert response.status_code == 200, "Ошибка авторизации"

    #Достаем токен из ответа
    token = response.json().get("token")
    assert token is not None, "В ответе не оказалось токена"

    session.headers.update({"Cookie": f"token={token}"})

    requester = CustomRequester(session, const.BASE_URL)

    return requester

@pytest.fixture
def booking_data():
    return data_gener.booking_data_generator()