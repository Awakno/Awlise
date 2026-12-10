import re

from bs4 import BeautifulSoup

from awlise.models.home import ChildProps, Home


def _parse_amount(text: str) -> tuple[float, str]:
    """
    Parses an amount such as "18,43 €" or "-1 234,50 €" into (value, currency).
    """
    text = text.replace("\xa0", " ").replace(" ", " ").strip()
    match = re.search(r"(-?[\d\s]+(?:[.,]\d+)?)\s*(\S*)$", text)
    if not match:
        return (0.0, "€")
    value = float(match.group(1).replace(" ", "").replace(",", "."))
    currency = match.group(2) or "€"
    return (value, currency)


def _split_name(full_name: str) -> tuple[str, str]:
    parts = full_name.split(" ", 1)
    return parts[0], parts[1] if len(parts) > 1 else ""


def _html_home_parser(html: str) -> Home:
    """
    Parses the HTML content of the home page (aliIndexClient.php).

    :param html: The HTML content of the home page.
    :return: A Home object containing the parsed data.
    """
    user_data = {}
    soup = BeautifulSoup(html, "html.parser")

    establishment = soup.find(class_="fam-entete__etablissement")
    if establishment:
        user_data["establishment"] = establishment.get_text(strip=True)

    # Responsible person: <p class="fam-convive__nom">Connecté sous : <strong>NAME</strong></p>
    name_tag = soup.find(class_="fam-convive__nom")
    if name_tag:
        strong = name_tag.find("strong")
        responsable = (strong or name_tag).get_text(" ", strip=True).replace("\xa0", " ")
        user_data["responsable"] = responsable
        first, last = _split_name(responsable)
        user_data["responsable_first_name"] = first
        user_data["responsable_last_name"] = last

    address = soup.find(class_="fam-convive__adresse")
    if address:
        user_data["adress"] = address.get_text("\n", strip=True)

    # Balance: <p class="fam-convive__solde">Solde au <time>..</time> : <strong class="fam-convive__montant">18,43 €</strong></p>
    amount = soup.find(class_="fam-convive__montant")
    user_data["balance"] = _parse_amount(amount.get_text()) if amount else (0.0, "€")
    balance_date = soup.select_one(".fam-convive__solde time")
    if balance_date:
        user_data["balance_date"] = balance_date.get_text(strip=True)

    # Children: <button class="fam-convive__enfant" name="CLI_ID" value="9944" aria-pressed="true">NAME <span class="fam-convive__tarif">(TARIF)</span></button>
    children = []
    selected = None
    for button in soup.find_all(class_="fam-convive__enfant"):
        rate_tag = button.find(class_="fam-convive__tarif")
        rate = rate_tag.get_text(strip=True).strip("()") if rate_tag else None
        if rate_tag:
            rate_tag.extract()
        name = button.get_text(" ", strip=True).replace("\xa0", " ")
        # Children are displayed as "LASTNAME Firstname".
        last, first = _split_name(name)
        child = ChildProps(
            id=button.get("value"),
            name=name,
            first_name=first,
            last_name=last,
            rate=rate,
            selected=button.get("aria-pressed") == "true",
        )
        children.append(child)
        if child.selected:
            selected = child

    if children:
        user_data["children"] = children
        user_data["childs"] = selected or children[0]

    return Home(**user_data)
