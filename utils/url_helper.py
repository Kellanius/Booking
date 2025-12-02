def booking_url(booking_id=None):
    """
    Возвращает URL для работы с бронированиями.
    """
    if booking_id:
        return f"/booking/{booking_id}"
    else:
        return "/booking"