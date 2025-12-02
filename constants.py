BASE_URL = "https://restful-booker.herokuapp.com"

HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json"
}

AUTH_DATA = {"username": "admin", "password": "password123"}


########################################
        # Метод для создания URL (не нужен из-за реквестера)
########################################
#def get_booking_url(booking_id=None):
#    if booking_id:
#        return f"{BASE_URL}/booking/{booking_id}"
#    else:
#        return f"{BASE_URL}/booking"