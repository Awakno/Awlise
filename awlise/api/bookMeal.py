from urllib.parse import urlencode

from bs4 import BeautifulSoup

from awlise.core.request import Request
from awlise.models.session import Session


def _form_fields(html: str, endpoint: str) -> dict[str, str] | None:
    """
    Collects the values a browser would submit for the reservation form:
    hidden/text inputs, checked radios/checkboxes and the submit button.
    """
    soup = BeautifulSoup(html, "html.parser")
    form = next(
        (
            f
            for f in soup.find_all("form", action=True)
            if f["action"].split("?", 1)[0].endswith(endpoint)
        ),
        None,
    )
    if form is None:
        return None

    fields: dict[str, str] = {}
    for field in form.find_all("input"):
        name = field.get("name")
        if not name:
            continue
        kind = (field.get("type") or "text").lower()
        if kind in ("radio", "checkbox") and not field.has_attr("checked"):
            continue
        if kind in ("submit", "image", "button"):
            continue
        fields[name] = field.get("value", "")

    button = form.find("button", attrs={"name": True})
    if button:
        fields[button["name"]] = button.get("value", "")

    return fields


def _has_error(html: str) -> bool:
    soup = BeautifulSoup(html, "html.parser")
    return soup.select_one(".fam-alerte--danger") is not None


async def bookMeal(
    session: Session,
    identifier: str,
    quantity: int = 1,
    cancel: bool = False,
) -> bool:
    """
    Books or cancels a meal reservation.

    :param session: The user session.
    :param identifier: The reservation date identifier (Booking.identifier).
    :param quantity: The quantity to reserve (booking only).
    :param cancel: True to cancel, False to book.
    :return: True on success, False otherwise.
    """
    identifier = identifier.strip()
    if not identifier:
        raise ValueError("Identifier cannot be empty.")
    if quantity < 1:
        raise ValueError("Quantity must be greater than 0.")

    endpoint = "aliReservationCancel.php" if cancel else "aliReservationDetail.php"

    request_get = Request(f"{endpoint}?date={identifier}")
    request_get.set_session(session.get("id"))
    response_get = await request_get.send(session)
    if response_get["status"] != 200:
        return False

    form_data = _form_fields(
        response_get["bytes"].decode("utf-8", errors="replace"), endpoint
    )
    if form_data is None:
        # No form: the day is not bookable/cancelable (anymore).
        return False

    if not cancel and "CONS_QUANTITE" in form_data:
        form_data["CONS_QUANTITE"] = str(quantity)

    request_post = Request(endpoint)
    request_post.set_session(session.get("id"))
    request_post.set_form_data(urlencode(form_data))
    response_post = await request_post.send(session)

    if not 200 <= response_post["status"] < 400:
        return False
    return not _has_error(response_post["bytes"].decode("utf-8", errors="replace"))
