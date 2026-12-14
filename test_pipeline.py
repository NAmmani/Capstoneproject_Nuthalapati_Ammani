import sqlite3
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from database import CountryDatabaseManager
from main import app, get_database
from models import Country, CountryDetails
from scraper import parse_countries


def country_html(index: int, capital: str = "Capital") -> str:
    return (
        f'<div class="country"><h3 class="country-name">Country {index}</h3>'
        f'<span class="country-capital">{capital}</span>'
        '<span class="country-population">1,234</span>'
        '<span class="country-area">1.4E7</span></div>'
    )


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.database = CountryDatabaseManager(Path(self.directory.name) / "countries.db")

    def tearDown(self):
        app.dependency_overrides.clear()
        self.directory.cleanup()

    def test_scraper_extracts_first_20_and_numeric_values(self):
        html = "".join(country_html(i, "None" if i == 0 else "Capital") for i in range(21))
        countries = parse_countries(html)
        self.assertEqual(len(countries), 20)
        self.assertEqual(countries[0].capital, "None")
        self.assertEqual(countries[0].population, 1234)
        self.assertEqual(countries[0].area, 14000000)
        self.assertEqual(countries[-1].name, "Country 19")

    def test_scraper_rejects_missing_or_duplicate_data(self):
        with self.assertRaises(ValueError):
            parse_countries(country_html(1))
        with self.assertRaises(ValueError):
            parse_countries(country_html(1) * 20)

    def test_database_crud_and_scrape_upsert(self):
        country = Country(name="Test Land", capital="One", population=10, area=1.5)
        self.database.create_country(country)
        with self.assertRaises(sqlite3.IntegrityError):
            self.database.create_country(country)
        details = CountryDetails(capital="Two", population=20, area=2)
        self.assertTrue(self.database.update_country(country.name, details))
        self.assertEqual(self.database.get_country(country.name)["capital"], "Two")
        self.database.save_scraped_countries([country])
        self.assertEqual(self.database.get_country(country.name)["capital"], "One")
        self.assertEqual(len(self.database.get_countries()), 1)
        self.assertTrue(self.database.delete_country(country.name))
        self.assertFalse(self.database.delete_country(country.name))
        self.assertIsNone(self.database.get_country(country.name))

    def test_api_crud_with_string_name(self):
        app.dependency_overrides[get_database] = lambda: self.database
        with TestClient(app) as client:
            country = {"name": "Åland Islands", "capital": "Mariehamn", "population": 10, "area": 2.5}
            self.assertEqual(client.post("/countries", json=country).status_code, 201)
            self.assertEqual(client.post("/countries", json=country).status_code, 409)
            self.assertEqual(client.get("/countries/Åland%20Islands").json(), country)
            self.assertEqual(len(client.get("/countries").json()), 1)
            updated = {"capital": "New Capital", "population": 20, "area": 3.5}
            self.assertEqual(client.put("/countries/Åland%20Islands", json=updated).status_code, 200)
            self.assertEqual(client.get("/countries/Åland%20Islands").json()["capital"], "New Capital")
            self.assertEqual(client.delete("/countries/Åland%20Islands").status_code, 204)
            self.assertEqual(client.get("/countries/Åland%20Islands").status_code, 404)
            self.assertEqual(client.put("/countries/missing", json=updated).status_code, 404)
            self.assertEqual(client.delete("/countries/missing").status_code, 404)
            self.assertEqual(client.post("/countries", json={**country, "population": -1}).status_code, 422)


if __name__ == "__main__":
    unittest.main()
