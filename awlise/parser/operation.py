from bs4 import BeautifulSoup

from awlise.models.operation import Operation


def _parse_number(text: str) -> float | None:
    text = text.replace("\xa0", "").replace(" ", "").replace(",", ".").replace("€", "")
    if not text:
        return None
    return abs(float(text))


def _html_operation_parser(html: str | bytes) -> list[Operation]:
    """
    Parses the HTML of the financial operations page (aliOperationsFin.php).

    Returns the detailed entries ("Détail des écritures") of every account.

    :param html: The HTML of the page.
    :return: A list of Operation objects.
    """
    soup = BeautifulSoup(html, "html.parser")
    operations = []

    for account in soup.find_all(class_="operations__compte"):
        header = account.find(class_="operations__entete")
        account_name = header.get_text(strip=True) if header else None

        table = account.find("table", class_="operations__tableau--ecritures")
        if table is None:
            continue

        for row in table.select("tbody tr"):
            date = row.find("td", class_="operations__date")
            text = row.find(class_="operations__texte") or row.find(
                "td", class_="operations__designation"
            )
            debit = row.find("td", class_="operations__debit")
            credit = row.find("td", class_="operations__credit")

            operations.append(
                Operation(
                    date=(date.get_text(strip=True) or None) if date else None,
                    description=text.get_text(" ", strip=True) if text else None,
                    debit=_parse_number(debit.get_text()) if debit else None,
                    credit=_parse_number(credit.get_text()) if credit else None,
                    account=account_name,
                )
            )

    return operations
