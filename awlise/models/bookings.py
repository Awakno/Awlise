from typing import Optional

import pydantic


class Booking(pydantic.BaseModel):
    """
    A booking object (one day of the reservation calendar).

    status is one of:
    - "available": the day can be booked (identifier is set).
    - "reserved": the day is booked (identifier is set when cancelable).
    - "non-reservable": the day is closed / cannot be booked.
    - "past": the day is in the past.
    """
    status: str
    cancelable: bool = False
    link: Optional[str] = None
    date: Optional[str] = None  # ISO 8601 (YYYY-MM-DD)
    identifier: Optional[str] = None  # URL-encoded "date" token used by bookMeal.
    meal: Optional[str] = None  # Time slot, e.g. "DEJEUNER".
    today: bool = False
