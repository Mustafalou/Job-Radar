"""Pays d'une offre, déduit du champ « lieu » des alertes LinkedIn.

LinkedIn écrit le lieu de plusieurs façons, selon la langue de l'alerte :
  "Anvers, Région flamande, Belgique", "Madrid, Comunidad de Madrid, España",
  "Brussels Metropolitan Area", "Bruxelles", "Belgique", "Union européenne"...
On regarde d'abord chaque morceau (de la fin vers le début) pour un nom de pays,
puis les villes et régions connues. Sinon : "Autre".
"""
import re
import unicodedata

# Nom affiché -> façons de l'écrire (FR, EN, NL, ES, DE), en minuscules sans accents
COUNTRIES = {
    "Belgique": ["belgique", "belgium", "belgie", "belgien", "belgica"],
    "Espagne": ["espagne", "spain", "espana", "spanje", "spanien"],
    "France": ["france", "frankrijk", "francia", "frankreich"],
    "Pays-Bas": ["pays-bas", "netherlands", "nederland", "the netherlands", "paises bajos", "niederlande"],
    "Luxembourg": ["luxembourg", "luxemburg", "luxemburgo"],
    "Allemagne": ["allemagne", "germany", "duitsland", "alemania", "deutschland"],
    "Royaume-Uni": ["royaume-uni", "united kingdom", "uk", "verenigd koninkrijk", "reino unido"],
    "Suisse": ["suisse", "switzerland", "zwitserland", "suiza", "schweiz"],
    "Portugal": ["portugal"],
    "Italie": ["italie", "italy", "italie", "italia", "italien"],
    "Irlande": ["irlande", "ireland", "ierland", "irlanda"],
    "Colombie": ["colombie", "colombia"],
    "Mexique": ["mexique", "mexico"],
    "Union européenne": ["union europeenne", "european union", "europese unie", "union europea", "emea", "europe"],
}

# Villes et régions fréquentes quand le pays n'est pas écrit
PLACES = {
    "Belgique": ["bruxelles", "brussels", "brussel", "anvers", "antwerp", "antwerpen", "gand", "ghent", "gent",
                 "liege", "luik", "namur", "charleroi", "louvain", "leuven", "mons", "malines", "mechelen",
                 "hasselt", "bruges", "brugge", "courtrai", "kortrijk", "wavre", "nivelles", "ottignies",
                 "louvain-la-neuve", "zaventem", "diegem", "machelen", "vilvorde", "vilvoorde", "courcelles",
                 "wallonie", "wallonia", "region wallonne", "flandre", "flanders", "vlaanderen",
                 "region flamande", "region de bruxelles-capitale"],
    "Espagne": ["madrid", "barcelona", "barcelone", "valencia", "valence", "sevilla", "seville", "malaga",
                "bilbao", "zaragoza", "saragosse", "cataluna", "catalunya", "catalogne", "andalucia"],
    "France": ["paris", "lille", "lyon", "ile-de-france"],
    "Pays-Bas": ["amsterdam", "rotterdam", "eindhoven", "utrecht", "den haag", "the hague"],
    "Colombie": ["bogota", "medellin", "cali"],
    "Mexique": ["ciudad de mexico", "mexico city", "guadalajara", "monterrey"],
}

OTHER = "Autre"


def _norm(text: str) -> str:
    """Minuscules, sans accents, espaces simples."""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", text).strip().lower()


_COUNTRY_BY_NAME = {alias: name for name, aliases in COUNTRIES.items() for alias in aliases}
_COUNTRY_BY_PLACE = {place: name for name, places in PLACES.items() for place in places}


def country_of(location: str | None) -> str:
    """Pays affiché pour un lieu LinkedIn, ou "Autre" si inconnu."""
    if not location:
        return OTHER
    parts = [_norm(p) for p in location.split(",") if p.strip()]
    for part in reversed(parts):  # le pays est d'habitude à la fin
        if part in _COUNTRY_BY_NAME:
            return _COUNTRY_BY_NAME[part]
    for part in parts:
        # "Brussels Metropolitan Area", "Région de Madrid" : on cherche un mot connu dans le morceau
        for place, name in _COUNTRY_BY_PLACE.items():
            if re.search(rf"(^|[\s-]){re.escape(place)}($|[\s-])", part):
                return name
    return OTHER
