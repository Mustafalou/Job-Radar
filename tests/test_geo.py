import pytest

from jobradar.geo import country_of


@pytest.mark.parametrize("location, country", [
    ("Anvers, Région flamande, Belgique", "Belgique"),
    ("Antwerp, Flemish Region, Belgium", "Belgique"),
    ("Madrid, Comunidad de Madrid, España", "Espagne"),
    ("Brussels Metropolitan Area", "Belgique"),
    ("Bruxelles", "Belgique"),
    ("Région de Bruxelles-Capitale, Belgique", "Belgique"),
    ("Barcelona", "Espagne"),
    ("Belgique", "Belgique"),
    ("Union européenne", "Union européenne"),
    ("Paris et périphérie", "France"),
    ("Tokyo, Japon", "Autre"),
    ("", "Autre"),
    (None, "Autre"),
])
def test_country_of(location, country):
    assert country_of(location) == country


def test_mot_partiel_ignore():
    # "gent" ne doit pas attraper "Agents" ni "Argentine"
    assert country_of("Argentine") == "Autre"
