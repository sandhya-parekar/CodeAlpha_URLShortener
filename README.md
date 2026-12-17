# CodeAlpha_URLShortener

A URL shortener built with Flask and SQLite for CodeAlpha Backend Development, Task 1.

## Features
- Shorten long URLs, with validation and clear error messages
- Same URL always returns the same short code
- Redirection, custom 404 page, history page, copy button

## Technologies
Python, Flask, SQLite, HTML5, CSS3, JavaScript

## Project Structure
- `app.py`: routes, validation, database
- `test_app.py`: automated tests
- `templates/`: HTML pages
- `static/`: CSS and JavaScript

## Installation and Running (Windows PowerShell)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## API
| Method | Route | Purpose |
|---|---|---|
| POST | `/api/shorten` | Create a short URL |
| GET | `/<short_code>` | Redirect (302) or 404 |
| GET | `/history` | Latest 100 links |

Request: `{"url": "https://example.com/long/path"}`

Response (201 new, 200 existing):
```json
{
  "original_url": "https://example.com/long/path",
  "short_code": "aB3xY9",
  "short_url": "http://127.0.0.1:5000/aB3xY9",
  "message": "Short URL created."
}
```
Invalid input returns 400 with `{"error": "..."}`.

## Screenshots
![Home page](screenshots/home.png)
![History page](screenshots/history.png)

## Future Improvements
Click analytics, custom aliases, link expiry, user accounts, rate limiting.
