# smd-app

Personal finance ledger for the command line: balances, spending and monthly reports from a CSV file.

## Run it

    uv run ledger import
    uv run ledger balance
    uv run ledger spending
    uv run ledger months
    uv run ledger add 2026-04-01 checking Coffee restaurants -3.20

## Roadmap

- A database instead of a CSV file
- A web API and a dashboard

## Author 

jvfuentes06

## Run with Docker

You need Docker Desktop running.

1. Copy the example settings. Edit `.env` if you want a different password:

        cp .env.example .env

2. Build and start the API and the database:

        docker compose up --build

3. The API is at http://localhost:8000 and its documentation at http://localhost:8000/docs.

4. Stop it with `docker compose down`. The data is kept in a Docker volume and survives restarts. `docker compose down -v` deletes the volume too.
