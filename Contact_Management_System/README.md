# Task 2: Contact Management System

A REST API built with Python, Flask and SQLite to manage personal and professional contacts.

## Features
- Add, update, delete and view contacts
- Search by name, email or phone
- Sorting and pagination
- Input validation and duplicate prevention (email and phone)
- Meaningful error responses with proper HTTP status codes
- Organized into models, controllers and routes

## Setup
```bash
pip install flask flask-sqlalchemy
python app.py
```
Server runs at http://127.0.0.1:5002

## Endpoints
| Method | Endpoint | Description |
|---|---|---|
| POST | /contacts | Add a contact |
| GET | /contacts | List contacts (search, sort, pagination) |
| GET | /contacts/<id> | Get one contact |
| PUT | /contacts/<id> | Update a contact |
| DELETE | /contacts/<id> | Delete a contact |
| GET | /view | Output page showing all contacts in a table |

## Query Parameters
`search`, `name`, `email`, `phone`, `company`, `contact_type`, `sort_by`, `order`, `page`, `per_page`

## Example
POST /contacts
```json
{"name": "Ravi Kumar", "email": "ravi@mail.com", "phone": "9876543210", "company": "TCS"}
```

## Status Codes
| Code | Meaning |
|---|---|
| 200 | Success |
| 201 | Created |
| 400 | Invalid data |
| 404 | Not found |
| 409 | Duplicate contact |
