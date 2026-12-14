# Country Data Pipeline

This project scrapes the first 20 entries from the Scrape This Site country page,
stores them in SQLite, exposes CRUD endpoints, and exports an API response to CSV
and a scatter plot.

## Run on Windows

Open a PowerShell terminal in this folder:

```powershell
cd "C:\Users\Admin\Downloads\New folder\Capstoneproject"
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scraper.py
.\.venv\Scripts\python.exe -m uvicorn main:app --port 8001
```

Leave the server running. In another terminal, run:

```powershell
cd "C:\Users\Admin\Downloads\New folder\Capstoneproject"
.\.venv\Scripts\python.exe client.py
```

The client creates `exported_countries.csv` and `population_vs_area.png` in
this folder. The database is `countries.db` in the same folder. It persists
across server restarts. The source lists Antarctica's capital as the string
`None`; the scraper preserves that source value.

Open http://127.0.0.1:8001/docs to try the endpoints:

- `GET /countries` and `GET /countries/{country_name}`
- `POST /countries`
- `PUT /countries/{country_name}`
- `DELETE /countries/{country_name}`

For POST, provide `name`, `capital`, `population`, and `area`. For PUT, provide
`capital`, `population`, and `area`; the name in the URL remains the primary key.
Country names are case-sensitive. Duplicate names return 409, and missing
countries return 404. The first scrape inserts 20 records. Running the scraper
again refreshes those 20 by name and leaves other records untouched.

For example, to create a country:

```json
{"name": "Example", "capital": "Example City", "population": 1000, "area": 25.5}
```

To run the tests:

```powershell
.\.venv\Scripts\python.exe -m unittest -v
```
