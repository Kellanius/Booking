# Функции для проверок

from faker import Faker
import pytest
import requests
import constants as const
import utils.data_generator as data_gener
import utils.api_functions as api_funcs
from custom_requester.custom_requester import CustomRequester
from utils.url_helper import booking_url

################################################################################
                                # Вспомогательные функции
################################################################################

########################################
# Обработка ответа, если вдруг пришел не json (т.к. в этом API при 500 ответе приходит не json и всё падает)
########################################
def safe_get_bookingid(response):
    if response.status_code >= 400:
        content_type = response.headers.get("Content-Type", "")
        if "application/json" not in content_type:
            return None

    try:
        return response.json().get("bookingid")
    except ValueError:
        return None


########################################
        # Сравнение результатов
########################################
def assert_equal(expected, actual):
    assert expected == actual, f"Ожидается {expected}, пришло {actual}"


################################################################################
                                # ПОЗИТИВНЫЕ ПРОВЕРКИ
################################################################################

########################################
# Бронирование создано с корректными данными + получение айди бронирования
########################################
def assert_create_booking_successful(create_booking_response, booking_data):

    # Бронь создана
    assert_equal(200, create_booking_response.status_code)
    # Достаю айди брони
    booking_id = create_booking_response.json().get("bookingid")
    # Айди имеется
    assert booking_id is not None, "Идентификатор брони не найден в ответе"
    # Имя и сумма в брони совпадают с тем что было отправлено
    assert_equal(booking_data["firstname"], create_booking_response.json()["booking"]["firstname"])
    assert_equal(booking_data["totalprice"], create_booking_response.json()["booking"]["totalprice"])

    # Возвращаю ID
    return booking_id

########################################
# Информацию о бронировании можно получить по ID
########################################
def assert_booking_data(booking_api, booking_id, booking_data):

    # Для получения информации о бронировании (использования метода get_booking)
    # важно передавать в метод assert_booking_data экземпляр с сессией booking_api,
    # так как именно там находится метод get_booking
    get_booking_response = booking_api.get_booking(booking_id)

    # Проверки, что бронирование имеется с корректными данными (которые были переданы изначально)
    assert_equal(200, get_booking_response.status_code)
    assert_equal(booking_data["lastname"], get_booking_response.json().get("lastname"))


########################################
            # Метод PUT
########################################
def assert_full_editing_booking(put_booking_response, booking_api, booking_id, new_booking_data_for_put):

    # Метод выполнен успешно
    assert_equal(200, put_booking_response.status_code)

    # Получение информации о бронировании
    get_booking_response = booking_api.get_booking(booking_id)

    # Имя, фамилия и сумма обновились
    assert_equal(new_booking_data_for_put["firstname"], get_booking_response.json()["firstname"])
    assert_equal(new_booking_data_for_put["lastname"], get_booking_response.json()["lastname"])
    assert_equal(new_booking_data_for_put["totalprice"], get_booking_response.json()["totalprice"])


########################################
            # Метод PATCH
########################################
def assert_some_editing_booking(patch_booking_response, booking_api, booking_id, new_random_booking_data_for_patch):

    # Метод выполнен успешно
    assert_equal(200, patch_booking_response.status_code)

    # Получение информации о бронировании
    get_booking_response = booking_api.get_booking(booking_id)

    # Имя и сумма обновились, фамилия осталась прежней
    assert_equal(new_random_booking_data_for_patch["firstname"], get_booking_response.json()["firstname"])
    assert_equal(new_random_booking_data_for_patch["totalprice"], get_booking_response.json()["totalprice"])
    assert new_random_booking_data_for_patch["lastname"] != get_booking_response.json()["lastname"], "Фамилия не должна совпадать"


########################################
            # Метод DELETE
########################################
def assert_delete_booking(deleted_booking_response, booking_api, booking_id):

    # Бронь удалена
    assert_equal(201, deleted_booking_response.status_code)

    # Получение информации о бронировании - ожидаем 404
    get_booking_response = booking_api.get_booking(booking_id, 404)


################################################################################
                                # НЕГАТИВНЫЕ ПРОВЕРКИ
################################################################################

########################################
# Бронирование не создано без имени
########################################
def assert_dont_create_booking_without_firstname(booking_without_firstname_response):
    # Статус ответа 400
    assert booking_without_firstname_response.status_code >= 400, "Бронирование было создано без имени"

    # Проверка, что бронь точно не создана
    # Пробую достать айди брони
    bookingid = safe_get_bookingid(booking_without_firstname_response)
    # Айди отсутствует
    assert_equal(None, bookingid)


########################################
# Бронирование создано со строкой в сумме, но строка преобразовалось в null
########################################
def assert_dont_create_booking_with_str_in_totalprice(booking_with_str_in_totalprice_response, booking_api):
    # Статус ответа 200
    assert_equal(200, booking_with_str_in_totalprice_response.status_code)

    # Достаю айди брони
    bookingid = safe_get_bookingid(booking_with_str_in_totalprice_response)

    # Получение информации о бронировании
    get_booking_with_str_in_totalprice_response = booking_api.get_booking(bookingid)

    # Достаю totalprice и смотрю что он преобразовался в null
    assert_equal(None, get_booking_with_str_in_totalprice_response.json()["totalprice"])


########################################
# Проверка отсутствия бронирования с рандомным id
########################################
def assert_put_non_existent_booking(booking_api):

    faker = Faker()

    # Проверка, что бронирования с айди не существует (чтоб не попасть в существующую запись)
    fake_bookingid = faker.random_int(min=1000000000, max=9999999999)
    get_non_existent_booking_response = booking_api.get_booking(fake_bookingid)

    assert_equal(404, get_non_existent_booking_response.status_code)

    return fake_bookingid

########################################
            # PUT в никуда
########################################
def assert_full_editing_non_existent_booking(put_booking_non_existent_response):

    # Метод выполнен с ошибкой
    assert_equal(405, put_booking_non_existent_response.status_code)


########################################
        # DELETE без авторизации
########################################
def assert_dont_delete_booking_without_auth(deleted_booking_response, booking_api, booking_id):

    # Бронь не удалена
    assert_equal(403, deleted_booking_response.status_code)

    # Получение информации о бронировании
    get_booking_response = booking_api.get_booking(booking_id)

    # Бронирование имеется
    assert_equal(200, get_booking_response.status_code)


########################################
        # PUT с пустыми данными (странно что так можно и приходит 200 ответ, но ок)
########################################
def assert_full_editing_booking_zero_data(put_zero_booking_response, booking_api, booking_id, new_booking_zero_data_for_put):

    # Метод выполнен с ошибкой
    assert_equal(200, put_zero_booking_response.status_code)

    # Получение информации о бронировании
    get_booking_response = booking_api.get_booking(booking_id)

    # Имя, фамилия и сумма обновились
    assert_equal(new_booking_zero_data_for_put["firstname"], get_booking_response.json()["firstname"])
    assert_equal(new_booking_zero_data_for_put["lastname"], get_booking_response.json()["lastname"])
    assert_equal(None, get_booking_response.json()["totalprice"])

########################################
# Метод PATCH с пустыми данными
########################################
def assert_some_editing_zero_booking(patch_zero_booking_response, booking_api, booking_id_zero_path, new_random_booking_data_for_zero_patch):
    # Метод выполнен успешно
    assert_equal(200, patch_zero_booking_response.status_code)

    # Получение информации о бронировании
    get_booking_response = booking_api.get_booking(booking_id_zero_path)

    # Имя и сумма обновились, фамилия осталась прежней
    assert_equal(None, get_booking_response.json()["firstname"])
    assert_equal(None, get_booking_response.json()["totalprice"])
    assert new_random_booking_data_for_zero_patch["lastname"] != get_booking_response.json()["lastname"], "Фамилия не должна совпадать"


########################################
# Метод GET в несуществующее бронирование
########################################
def assert_get_to_non_existent_booking(non_existent_get_booking_response):
    assert_equal(404, non_existent_get_booking_response.status_code)


########################################
    # DELETE в несуществующий ресурс
########################################
def assert_delete_to_non_existent_booking(deleted_to_non_existent_booking_response):

    # Бронь удалена
    assert_equal(404, deleted_to_non_existent_booking_response.status_code)

