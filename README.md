# Job Feed API

A small Python job feed that cleans and searches 325 fictional job posts.

## Features

- Normalizes city names and common aliases.
- Parses experience requirements, including ranges such as 0-2 yrs.
- Removes duplicate listings using company, title, and city.
- Filters fresher-friendly jobs (0 or 1 years of experience).
- Searches jobs by city and title.
- Returns results newest first.
- Provides a JSON HTTP API using Flask.

## Requirements

- Python 3.9+
- Dependencies listed in requirements.txt

## Setup

Create a virtual environment and install dependencies.

### Windows (PowerShell)

    py -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt

### Linux / macOS

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt

## Run tests

### Windows

    .\.venv\Scripts\python.exe -m pytest -q

### Linux / macOS

    .venv/bin/python -m pytest -q

## Start the API

### Windows

    .\.venv\Scripts\python.exe -m flask --app jobfeed.api run

### Linux / macOS

    .venv/bin/python -m flask --app jobfeed.api run

API address: http://127.0.0.1:5000

## API endpoint

### GET /jobs

Returns a JSON array of matching jobs, sorted newest first.

Parameters:

- city: Filters by normalized city name.
- q: Case-insensitive substring search in job title.

Examples:

- /jobs
- /jobs?city=Pune
- /jobs?q=analyst
- /jobs?city=Pune&q=analyst

Fresher filtering is enabled by default. Blank parameters are treated as missing. For repeated parameters, the first value is used. No matches return HTTP 200 with an empty JSON array.
