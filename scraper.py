import requests
from bs4 import BeautifulSoup

from database import CountryDatabaseManager
from models import Country


SOURCE_URL = "https://www.scrapethissite.com/pages/simple/"
COUNTRY_LIMIT = 20


def parse_countries(html: bytes | str) -> list[Country]:
    soup = BeautifulSoup(html, "html.parser")
    elements = soup.select("div.country")
    if len(elements) < COUNTRY_LIMIT:
        raise ValueError(f"Expected at least {COUNTRY_LIMIT} countries, found {len(elements)}")

    countries = []
    for element in elements[:COUNTRY_LIMIT]:
        fields = {}
        for field in ("name", "capital", "population", "area"):
            node = element.select_one(f".country-{field}")
            if node is None:
                raise ValueError(f"Missing country-{field} in source page")
            fields[field] = node.get_text(strip=True)
        fields["population"] = fields["population"].replace(",", "")
        fields["area"] = fields["area"].replace(",", "")
        countries.append(Country(**fields))

    if len({country.name for country in countries}) != COUNTRY_LIMIT:
        raise ValueError("The first 20 countries contain duplicate names")
    return countries


def main() -> None:
    response = requests.get(SOURCE_URL, timeout=30)
    response.raise_for_status()
    countries = parse_countries(response.content)
    CountryDatabaseManager().save_scraped_countries(countries)
    print(f"Saved {len(countries)} countries to countries.db.")


if __name__ == "__main__":
    main()
