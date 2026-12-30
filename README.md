# Student Management API (FastAPI + Django ORM)

FastAPI handles the API. Django handles the database.

## Run it

Open a terminal in this folder (the one with `manage.py`).

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
uvicorn api.main:app --reload
```

On Mac or Linux, use `source venv/bin/activate` for the second line.

Open http://127.0.0.1:8000/docs to test the API in the browser.

## Files to read, in order

1. `students/models.py`: the database table
2. `api/main.py`: the whole API, explained step by step
3. `config/settings.py`: created by Django; we only added `"students"` to `INSTALLED_APPS`

## Endpoints

| Method | URL | What it does |
| --- | --- | --- |
| POST | `/api/students/` | Add a student |
| GET | `/api/students/` | Get all students |
| GET | `/api/students/{id}` | Get one student |
| PATCH | `/api/students/{id}` | Update some fields |
| DELETE | `/api/students/{id}` | Delete a student |

Sample data for POST:

```json
{
  "name": "Arun",
  "email": "arun@gmail.com",
  "age": 22,
  "course": "Python"
}
```

## Optional: Django admin

```bash
python manage.py createsuperuser
python manage.py runserver 8001
```

Open http://127.0.0.1:8001/admin. Port 8001 is used because FastAPI is already on 8000.
