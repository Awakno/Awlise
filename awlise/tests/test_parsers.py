"""
Offline tests for the HTML parsers, using anonymized snippets of the
"fam-*" design system pages Alise rolled out in late 2026.

Run with: python -m pytest awlise/tests/test_parsers.py
"""

from awlise.api.bookMeal import _form_fields
from awlise.api.login import AuthenticationError, _check_authentication
from awlise.parser.bookings import _html_booking_parser
from awlise.parser.home import _html_home_parser
from awlise.parser.operation import _html_operation_parser

HOME_HTML = """
<header class="fam-entete"><p class="fam-entete__service">Espace famille -
<span class="fam-entete__etablissement">LYCEE TEST</span></p></header>
<section class="fam-convive">
  <p class="fam-convive__nom">Connecté sous : <strong>JEAN DUPONT</strong></p>
  <p class="fam-convive__adresse">1 RUE TEST<br>75000 PARIS</p>
  <form class="fam-convive__choix" method="post" action="aliIndexClient.php">
    <button type="submit" class="fam-convive__enfant" name="CLI_ID" value="1" aria-pressed="false">DUPONT MARIE <span class="fam-convive__tarif">(DP TICKET)</span></button>
    <button type="submit" class="fam-convive__enfant" name="CLI_ID" value="2" aria-pressed="true">DUPONT PAUL <span class="fam-convive__tarif">(DP TICKET - TR J)</span></button>
  </form>
  <p class="fam-convive__solde">Solde au <time>10/12/2026</time> : <strong class="fam-convive__montant">-1 234,50 €</strong></p>
</section>
"""

BOOKING_HTML = """
<section class="fam-pile"><h2>DEJEUNER</h2>
<table class="fam-mois"><caption class="fam-mois__titre">Décembre 2026</caption><tbody><tr>
<td></td>
<td class="fam-mois__jour fam-mois__jour--passe"><span class="fam-mois__contenu"><span class="fam-mois__chiffre">1</span></span></td>
<td class="fam-mois__jour fam-mois__jour--ferme fam-mois__jour--aujourdhui"><span class="fam-mois__chiffre">2</span></td>
<td class="fam-mois__jour fam-mois__jour--reserve"><a class="fam-mois__lien" href="aliReservationCancel.php?date=AAA%3D"><span class="fam-mois__chiffre">3</span></a></td>
<td class="fam-mois__jour fam-mois__jour--reservable"><a class="fam-mois__lien" href="aliReservationDetail.php?date=BBB%3D"><span class="fam-mois__chiffre">4</span></a></td>
<td class="fam-mois__jour fam-mois__jour--non-annulable"><span class="fam-mois__chiffre">5</span></td>
</tr></tbody></table>
<table class="fam-mois"><caption class="fam-mois__titre">Janvier 2027</caption><tbody><tr>
<td class="fam-mois__jour fam-mois__jour--ferme"><span class="fam-mois__chiffre">1</span></td>
</tr></tbody></table></section>
"""

OPERATIONS_HTML = """
<section class='operations__compte'>
  <h2 class='operations__entete'>Avance repas</h2>
  <table class='operations__tableau operations__tableau--synthese'><tbody>
    <tr><td class='operations__date'>10/12/26</td><td class='operations__designation'><span class='operations__texte'>REPAS</span></td>
    <td class='operations__debit'>-99.00</td><td class='operations__credit'></td></tr>
  </tbody></table>
  <table class='operations__tableau operations__tableau--ecritures'><tbody>
    <tr><td class='operations__date'>10/12/26</td><td class='operations__designation'><span class='operations__icone'><i></i></span> <span class='operations__texte'>DEJEUNER</span></td>
    <td class='operations__debit'>-4.66</td><td class='operations__credit'></td></tr>
    <tr><td class='operations__date'></td><td class='operations__designation'><span class='operations__texte'>REPORT</span></td>
    <td class='operations__debit'></td><td class='operations__credit'>0.17</td></tr>
  </tbody></table>
</section>
"""

BOOK_FORM_HTML = """
<form class="fam-convive__choix" method="post" action="aliIndexClient.php"><button name="CLI_ID" value="2">X</button></form>
<form id="frmReservation" method="post" action="aliReservationDetail.php">
  <input type="hidden" name="CONS_QUANTITE" value="1">
  <input type="hidden" name="restaurant" value="1" />
  <input type="hidden" name="valide_form" value="1" />
  <button type="submit" name="btnOK" value="Valider">Réserver</button>
</form>
"""

CANCEL_FORM_HTML = """
<form id="frmPaiement" method="post" action="aliReservationCancel.php">
  <input type="radio" name="ref" value="cancel" checked required>
  <input type="radio" name="ref" value="other">
  <input type="hidden" name="valide_form" value="1" />
  <button type="submit" name="btnOK" value="Valider">Annuler</button>
</form>
"""

LOGIN_ERROR_HTML = """
<div class="fam-alerte fam-alerte--danger" role="alert"><p class="fam-alerte__titre">Identifiant ou mot de passe incorrect !</p></div>
<form id="frmAuthentification" method="post"></form>
"""


def test_home():
    home = _html_home_parser(HOME_HTML)
    assert home.establishment == "LYCEE TEST"
    assert home.responsable == "JEAN DUPONT"
    assert home.responsable_first_name == "JEAN"
    assert home.adress == "1 RUE TEST\n75000 PARIS"
    assert home.balance == (-1234.5, "€")
    assert home.balance_date == "10/12/2026"
    assert len(home.children) == 2
    assert home.childs.id == "2"
    assert home.childs.first_name == "PAUL"
    assert home.childs.last_name == "DUPONT"
    assert home.childs.rate == "DP TICKET - TR J"


def test_bookings():
    bookings = {b["date"]: b for b in _html_booking_parser(BOOKING_HTML)}
    assert set(bookings) == {
        "2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04", "2026-12-05", "2027-01-01",
    }
    assert bookings["2026-12-01"]["status"] == "past"
    assert bookings["2026-12-02"]["status"] == "non-reservable"
    assert bookings["2026-12-02"]["today"] is True
    assert bookings["2026-12-03"]["status"] == "reserved"
    assert bookings["2026-12-03"]["cancelable"] is True
    assert bookings["2026-12-03"]["identifier"] == "AAA%3D"
    assert bookings["2026-12-04"]["status"] == "available"
    assert bookings["2026-12-04"]["identifier"] == "BBB%3D"
    assert bookings["2026-12-05"]["status"] == "reserved"
    assert bookings["2026-12-05"]["cancelable"] is False
    assert bookings["2026-12-04"]["meal"] == "DEJEUNER"


def test_operations():
    operations = _html_operation_parser(OPERATIONS_HTML)
    assert len(operations) == 2  # synthesis table is ignored
    assert operations[0].date == "10/12/26"
    assert operations[0].description == "DEJEUNER"
    assert operations[0].debit == 4.66
    assert operations[0].credit is None
    assert operations[0].account == "Avance repas"
    assert operations[1].date is None
    assert operations[1].credit == 0.17


def test_book_form():
    assert _form_fields(BOOK_FORM_HTML, "aliReservationDetail.php") == {
        "CONS_QUANTITE": "1",
        "restaurant": "1",
        "valide_form": "1",
        "btnOK": "Valider",
    }
    assert _form_fields(BOOK_FORM_HTML, "aliReservationCancel.php") is None


def test_cancel_form():
    assert _form_fields(CANCEL_FORM_HTML, "aliReservationCancel.php") == {
        "ref": "cancel",
        "valide_form": "1",
        "btnOK": "Valider",
    }


def test_login_error():
    response = {"status": 200, "headers": [], "bytes": LOGIN_ERROR_HTML.encode()}
    try:
        _check_authentication(response)
    except AuthenticationError as e:
        assert "incorrect" in str(e)
    else:
        raise AssertionError("expected AuthenticationError")

    _check_authentication({"status": 302, "headers": [], "bytes": b""})
