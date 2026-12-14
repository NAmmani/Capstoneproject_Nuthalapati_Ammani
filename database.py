import sqlite3
from contextlib import closing
from pathlib import Path

from models import Country, CountryDetails


DATABASE_PATH = Path(__file__).resolve().parent / "countries.db"


class CountryDatabaseManager:
    def __init__(self, database_path: str | Path = DATABASE_PATH):
        self.database_path = database_path
        with closing(sqlite3.connect(self.database_path)) as connection, connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS countries (
                    name TEXT PRIMARY KEY NOT NULL,
                    capital TEXT NOT NULL,
                    population INTEGER NOT NULL CHECK (population >= 0),
                    area REAL NOT NULL CHECK (area >= 0)
                )
                """
            )

    def create_country(self, country: Country) -> None:
        with closing(sqlite3.connect(self.database_path)) as connection, connection:
            connection.execute(
                "INSERT INTO countries (name, capital, population, area) VALUES (?, ?, ?, ?)",
                (country.name, country.capital, country.population, country.area),
            )

    def get_countries(self) -> list[dict]:
        with closing(sqlite3.connect(self.database_path)) as connection:
            connection.row_factory = sqlite3.Row
            rows = connection.execute(
                "SELECT name, capital, population, area FROM countries ORDER BY rowid"
            ).fetchall()
        return [dict(row) for row in rows]

    def get_country(self, name: str) -> dict | None:
        with closing(sqlite3.connect(self.database_path)) as connection:
            connection.row_factory = sqlite3.Row
            row = connection.execute(
                "SELECT name, capital, population, area FROM countries WHERE name = ?",
                (name,),
            ).fetchone()
        return dict(row) if row is not None else None

    def update_country(self, name: str, details: CountryDetails) -> bool:
        with closing(sqlite3.connect(self.database_path)) as connection, connection:
            cursor = connection.execute(
                "UPDATE countries SET capital = ?, population = ?, area = ? WHERE name = ?",
                (details.capital, details.population, details.area, name),
            )
            return cursor.rowcount > 0

    def delete_country(self, name: str) -> bool:
        with closing(sqlite3.connect(self.database_path)) as connection, connection:
            cursor = connection.execute("DELETE FROM countries WHERE name = ?", (name,))
            return cursor.rowcount > 0

    def save_scraped_countries(self, countries: list[Country]) -> None:
        with closing(sqlite3.connect(self.database_path)) as connection, connection:
            connection.executemany(
                """
                INSERT INTO countries (name, capital, population, area)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(name) DO UPDATE SET
                    capital = excluded.capital,
                    population = excluded.population,
                    area = excluded.area
                """,
                [(c.name, c.capital, c.population, c.area) for c in countries],
            )
