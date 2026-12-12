# Task 3: To-Do List Backend

A REST API built with Python, Flask and SQLite to manage tasks.

## Features
- Add, update, delete and view tasks
- Mark tasks as completed or pending
- Search and filter by status, priority and category
- Sorting and pagination
- Input validation with proper HTTP status codes
- Structured with models, controllers and routes
- Bonus: due dates, priority levels and categories

## Setup
```bash
pip install flask flask-sqlalchemy
python app.py
```
Server runs at http://127.0.0.1:5001

## Endpoints
| Method | Endpoint | Description |
|---|---|---|
| POST | /tasks | Add a task |
| GET | /tasks | List tasks (filters, search, sort, pagination) |
| GET | /tasks/<id> | Get one task |
| PUT | /tasks/<id> | Update a task |
| DELETE | /tasks/<id> | Delete a task |
| PATCH | /tasks/<id>/complete | Mark completed |
| PATCH | /tasks/<id>/pending | Mark pending |
| GET | /view | Output page showing all tasks in a table |

## Query Parameters
`status`, `priority`, `category`, `search`, `sort_by`, `order`, `page`, `per_page`

## Example
POST /tasks
```json
{"title": "Finish homework", "priority": "high", "category": "study", "due_date": "2026-12-10"}
```

## Status Codes
| Code | Meaning |
|---|---|
| 200 | Success |
| 201 | Created |
| 400 | Invalid data |
| 404 | Not found |
