# Task 1: Student Record Management API

A REST API built with Python, Flask and SQLite to manage students, courses and enrollments.

## Features
- CRUD operations for students, courses and enrollments
- Input validation with clear error messages
- Search, sorting and pagination
- Proper HTTP status codes (200, 201, 400, 404, 409)
- Modular code: models, routes and app setup in separate files

## Tech Stack
Python, Flask, Flask-SQLAlchemy, SQLite

## Setup
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
The server runs at http://127.0.0.1:5000

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /students | Add a student |
| GET | /students | List students (search, sort, pagination) |
| GET | /students/<id> | Get one student |
| PUT | /students/<id> | Update a student |
| DELETE | /students/<id> | Delete a student |
| POST | /courses | Add a course |
| GET | /courses | List courses |
| GET | /courses/<id> | Get one course |
| PUT | /courses/<id> | Update a course |
| DELETE | /courses/<id> | Delete a course |
| POST | /enrollments | Enroll a student in a course |
| GET | /enrollments | List enrollments |
| PUT | /enrollments/<id> | Update a grade |
| DELETE | /enrollments/<id> | Remove an enrollment |

## Query Parameters (GET /students)
- `search`: search by name or email
- `min_age`: filter by minimum age
- `sort_by`: id, name, email or age
- `order`: asc or desc
- `page` and `per_page`: pagination

## Example
POST /students
```json
{"name": "Ravi", "email": "ravi@mail.com", "age": 20}
```

## Status Codes
| Code | Meaning |
|---|---|
| 200 | Success |
| 201 | Created |
| 400 | Invalid data |
| 404 | Not found |
| 409 | Duplicate (conflict) |
