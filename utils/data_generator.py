from faker import Faker

faker = Faker()

def booking_data_generator():
    return {
        "firstname": faker.first_name(),
        "lastname": faker.last_name(),
        "totalprice": faker.random_int(min=1000, max = 100000),
        "depositpaid": True,
        "bookingdates": {
            "checkin": "2025-12-05",
            "checkout": "2025-12-08"
        },
        "additionalneeds": faker.text(max_nb_chars=10)
    }


def booking_zero_generator():
    return {
        "firstname": "",
        "lastname": "",
        "totalprice": "",
        "depositpaid": "",
        "bookingdates": {
            "checkin": "",
            "checkout": ""
        },
        "additionalneeds": ""
    }