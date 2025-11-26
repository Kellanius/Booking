import pytest
import requests
import constants as const
import utils.data_generator as data_gener


class BookingAPI:
    # Закидываю сессию в класс. Всё остальное будет работать на базе этой сессии
    def __init__(self, session):
        self.session = session

    ########################################
            # Создание бронирования
    ########################################
    def create_booking(self, booking_data):
        return self.session.post(const.get_booking_url(), json=booking_data)

    ########################################
                # Метод GET
    ########################################
    def get_booking(self, booking_id):
        return self.session.get(const.get_booking_url(booking_id))

    ########################################
                # Метод PUT
    ########################################
    def full_editing_booking(self, booking_id):
        # генерация новых данных бронирования
        new_booking_data_for_put = data_gener.booking_data_generator()

        # Замена старых данных новыми
        put_booking_response = self.session.put(const.get_booking_url(booking_id), json=new_booking_data_for_put)

        return new_booking_data_for_put, put_booking_response


    ########################################
                # Метод PATCH
    ########################################
    def some_editing_booking(self, booking_id):
        # генерим рандомные данные, на которые будем заменять потом старые
        new_random_booking_data_for_patch = data_gener.booking_data_generator()

        # отправка PATH запроса с изменением имени и суммы
        patch_booking_response = self.session.patch(const.get_booking_url(booking_id),
                                      json={
                                          "firstname": new_random_booking_data_for_patch["firstname"],
                                          "totalprice": new_random_booking_data_for_patch["totalprice"]
                                      })

        return new_random_booking_data_for_patch, patch_booking_response


    ########################################
                # Метод DELETE
    ########################################
    def delete_booking(self, booking_id):
        # Удаляем бронирование
        return self.session.delete(const.get_booking_url(booking_id))


    ################################################################################
                                    # НЕГАТИВНЫЕ ФУНКЦИИ
    ################################################################################

    ########################################
    # Создание брони без обязательных данных
    ########################################
    def create_booking_without_firstname(self, booking_data):

        # Создание некорректных данных без имени
        incorrect_data = booking_data.copy()
        incorrect_data.pop("firstname")

        # Создание брони с некорректными данными
        booking_without_firstname_response = self.create_booking(incorrect_data)

        return booking_without_firstname_response

    ########################################
    # Создание брони со строкой в сумме
    ########################################
    def create_booking_with_str_in_totalprice(self, booking_data):

        # Создание некорректных данных со строкой в сумме
        incorrect_data = booking_data.copy()
        incorrect_data["totalprice"] = "СТО ТЫЩ"

        # Создание брони с некорректными данными
        booking_with_str_in_totalprice_response = self.create_booking(incorrect_data)

        return booking_with_str_in_totalprice_response

    ########################################
        # Метод PUT с пустыми данными
    ########################################
    def full_editing_booking_zero_data(self, booking_id):

        # генерация новых пустых данных бронирования
        new_booking_zero_data_for_put = data_gener.booking_zero_generator()

        # Замена старых данных новыми
        put_zero_booking_response = self.session.put(const.get_booking_url(booking_id), json=new_booking_zero_data_for_put)

        return new_booking_zero_data_for_put, put_zero_booking_response

    ########################################
            # Метод PATCH без данных
    ########################################

    def zero_editing_booking(self, booking_id_zero_path):
        # генерим рандомные данные
        new_random_booking_data_for_zero_patch = data_gener.booking_data_generator()

        # отправка PATH запроса с пустыми полями
        patch_zero_booking_response = self.session.patch(const.get_booking_url(booking_id_zero_path),
                                                    json={
                                                        "firstname": None,
                                                        "totalprice": None
                                                    })

        return new_random_booking_data_for_zero_patch, patch_zero_booking_response