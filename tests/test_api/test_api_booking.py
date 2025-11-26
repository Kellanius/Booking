import requests
import constants as const
import utils.data_generator as data_gener
import utils.api_functions as api_funcs
import utils.assertions as asrt

class TestBookings:

    ################################################################################
                                    # ПОЗИТИВНЫЕ ПРОВЕРКИ
    ################################################################################

    def test_positive_create_booking(self, booking_data, auth_session):

        ########################################
                    # Создание брони
        ########################################

        # Создаю экземпляр класса для работы с апи запросами
        booking_api = api_funcs.BookingAPI(auth_session)

        # Создаю бронирование
        create_booking_response = booking_api.create_booking(booking_data)

        ########################################
            # Тестирование созданной брони
        ########################################

        # Проверка создания брони и получение id брони
        booking_id = asrt.assert_create_booking_successful(create_booking_response, booking_data)

        # Проверяем, что бронирование можно получить по ID
        asrt.assert_booking_data(booking_api, booking_id, booking_data)

        ########################################
                # Реализация метода PUT
        ########################################

        # Генерирую новые данные бронирования (new_booking_data_for_put) + сразу выполняю PUT запрос (put_booking_response).
        # Результат сразу присваиваю в переменные
        new_booking_data_for_put, put_booking_response = booking_api.full_editing_booking(booking_id)

        ########################################
                # Тестирование метода PUT
        ########################################

        asrt.assert_full_editing_booking(put_booking_response, booking_api, booking_id, new_booking_data_for_put)

        ########################################
                # Реализация метода PATCH
        ########################################

        # Генерирую новые данные бронирования (new_random_booking_data_for_patch) + сразу выполняю PATCH запрос (patch_booking_response).
        # Результат сразу присваиваю в переменные
        new_random_booking_data_for_patch, patch_booking_response = booking_api.some_editing_booking(booking_id)

        ########################################
                # Тестирование метода PATCH
        ########################################

        asrt.assert_some_editing_booking(patch_booking_response, booking_api, booking_id, new_random_booking_data_for_patch)

        ########################################
                # Реализация метода DELETE
        ########################################

        # Удаляем бронирование
        deleted_booking_response = booking_api.delete_booking(booking_id)

        ########################################
                # Проверка метода DELETE
        ########################################

        asrt.assert_delete_booking(deleted_booking_response, booking_api, booking_id)


    ################################################################################
                                    # НЕГАТИВНЫЕ ПРОВЕРКИ
    ################################################################################
    def test_negative_create_booking(self, booking_data, auth_session):

        ########################################
            # Создание брони (некорректное)
        ########################################

        # Создаю экземпляр класса для работы с апи запросами
        booking_api = api_funcs.BookingAPI(auth_session)

        # Создаю бронирование без имени
        booking_without_firstname_response = booking_api.create_booking_without_firstname(booking_data)

        # Создаю бронирование со строкой в сумме
        booking_with_str_in_totalprice_response = booking_api.create_booking_with_str_in_totalprice(booking_data)


        ########################################
        # Тестирование ответов некорректных бронирований
        ########################################

        # Бронирование не создано без имени
        asrt.assert_dont_create_booking_without_firstname(booking_without_firstname_response)

        # Бронирование создано со строкой в сумме, но результат преобразован в null
        asrt.assert_dont_create_booking_with_str_in_totalprice(booking_with_str_in_totalprice_response, booking_api)


        ########################################
        # PUT в несуществующий ресурс
        ########################################

        # Проверка, что бронирования не существует по рандомному bookingid
        fake_bookingid = asrt.assert_put_non_existent_booking(booking_api)

        # Попытка заменить данные в несуществующем бронировании (qwer - ненужная переменная, т.к. full_editing_booking выдает 2 переменные)
        qwer, put_booking_non_existent_response = booking_api.full_editing_booking(fake_bookingid)

        # Проверка, что сервер вернул ошибку
        asrt.assert_full_editing_non_existent_booking(put_booking_non_existent_response)


        ########################################
        # Удаление ресурса без авторизации
        ########################################

        # Создание ресурса
        create_booking_response = booking_api.create_booking(booking_data)

        # Проверка создания брони и получение id брони
        booking_id = asrt.assert_create_booking_successful(create_booking_response, booking_data)

        # Попытка удаления ресурса без прав
        deleted_booking_response = requests.delete(const.get_booking_url(booking_id))

        # Проверка того что ресурс не удалён
        asrt.assert_dont_delete_booking_without_auth(deleted_booking_response, booking_api, booking_id)

        # Удаление бронирования с правами
        deleted_booking_response = booking_api.delete_booking(booking_id)

        # Проверка того что ресурс удалён
        asrt.assert_delete_booking(deleted_booking_response, booking_api, booking_id)


        ########################################
        # Передача пустых данных в PUT
        ########################################

        # Создание ресурса
        create_booking_response = booking_api.create_booking(booking_data)

        # Проверка создания брони и получение id брони
        booking_id = asrt.assert_create_booking_successful(create_booking_response, booking_data)

        # Отправка PUT с пустыми данными
        # Генерирую пустые данные бронирования (new_booking_zero_data_for_put) + сразу выполняю PUT запрос (put_zero_booking_response).
        # Результат сразу присваиваю в переменные
        new_booking_zero_data_for_put, put_zero_booking_response = booking_api.full_editing_booking_zero_data(booking_id)

        ########################################
        # Тестирование PUT с пустыми данными
        ########################################

        asrt.assert_full_editing_booking_zero_data(put_zero_booking_response, booking_api, booking_id, new_booking_zero_data_for_put)

        ########################################
                # Удаление бронирования
        ########################################
        deleted_booking_response = booking_api.delete_booking(booking_id)

        # Проверка DELETE
        asrt.assert_delete_booking(deleted_booking_response, booking_api, booking_id)


        ########################################
        # Передача пустых данных PATCH
        ########################################

        # Создание ресурса
        create_booking_response_zero_path = booking_api.create_booking(booking_data)

        # Проверка создания брони и получение id брони
        booking_id_zero_path = asrt.assert_create_booking_successful(create_booking_response_zero_path, booking_data)

        # Отправка PATCH с пустыми данными
        # Генерирую пустые данные бронирования (new_random_booking_data_for_zero_patch) + сразу выполняю PATCH запрос (patch_zero_booking_response).
        # Результат сразу присваиваю в переменные
        new_random_booking_data_for_zero_patch, patch_zero_booking_response = booking_api.zero_editing_booking(booking_id_zero_path)

        ########################################
        # Тестирование PATCH с пустыми данными
        ########################################

        asrt.assert_some_editing_zero_booking(patch_zero_booking_response, booking_api, booking_id_zero_path, new_random_booking_data_for_zero_patch)

        ########################################
                # Удаление бронирования
        ########################################
        deleted_booking_response = booking_api.delete_booking(booking_id_zero_path)

        # Проверка DELETE
        asrt.assert_delete_booking(deleted_booking_response, booking_api, booking_id_zero_path)


        ########################################
        # GET в несуществующий ресурс
        ########################################

        # Проверка, что бронирования не существует по рандомному bookingid
        fake_bookingid_for_get = asrt.assert_put_non_existent_booking(booking_api)

        # Попытка сделать GET запрос в несуществующий ресурс
        non_existent_get_booking_response = booking_api.get_booking(fake_bookingid_for_get)

        # Проверка, что запрос выдал ошибку
        asrt.assert_get_to_non_existent_booking(non_existent_get_booking_response)


        ########################################
        # DELETE в несуществующий ресурс
        ########################################
        deleted_to_non_existent_booking_response = booking_api.delete_booking(fake_bookingid_for_get)

        # Проверка DELETE
        asrt.assert_delete_to_non_existent_booking(deleted_to_non_existent_booking_response)



