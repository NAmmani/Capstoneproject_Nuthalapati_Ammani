import sqlite3
from functools import lru_cache

from fastapi import Depends, FastAPI, HTTPException, Response, status

from database import CountryDatabaseManager
from models import Country, CountryDetails


app = FastAPI(title="Country Data API")


@lru_cache
def get_database() -> CountryDatabaseManager:
    return CountryDatabaseManager()


@app.get("/countries", response_model=list[Country])
def list_countries(database: CountryDatabaseManager = Depends(get_database)):
    return database.get_countries()


@app.get("/countries/{country_name}", response_model=Country)
def get_country(country_name: str, database: CountryDatabaseManager = Depends(get_database)):
    country = database.get_country(country_name)
    if country is None:
        raise HTTPException(status_code=404, detail="Country not found")
    return country


@app.post("/countries", response_model=Country, status_code=status.HTTP_201_CREATED)
def create_country(country: Country, database: CountryDatabaseManager = Depends(get_database)):
    try:
        database.create_country(country)
    except sqlite3.IntegrityError as exc:
        if database.get_country(country.name) is None:
            raise
        raise HTTPException(status_code=409, detail="Country already exists") from exc
    return country


@app.put("/countries/{country_name}", response_model=Country)
def update_country(
    country_name: str,
    details: CountryDetails,
    database: CountryDatabaseManager = Depends(get_database),
):
    if not database.update_country(country_name, details):
        raise HTTPException(status_code=404, detail="Country not found")
    return {"name": country_name, **details.model_dump()}


@app.delete("/countries/{country_name}", status_code=status.HTTP_204_NO_CONTENT)
def delete_country(country_name: str, database: CountryDatabaseManager = Depends(get_database)):
    if not database.delete_country(country_name):
        raise HTTPException(status_code=404, detail="Country not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
