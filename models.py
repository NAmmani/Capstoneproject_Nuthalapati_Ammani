from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints


CountryName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class CountryDetails(BaseModel):
    capital: str
    population: int = Field(ge=0, le=9223372036854775807)
    area: float = Field(ge=0, allow_inf_nan=False)


class Country(CountryDetails):
    name: CountryName
