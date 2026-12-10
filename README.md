# CodeCraftHub Flask API

CodeCraftHub is a Flask-based REST API for managing courses. It supports creating, viewing, updating, and deleting courses.

Course data is stored locally in a `courses.json` file, so no external database is required.

## Features

- Create courses
- List all courses
- View one course
- Update courses
- Delete courses
- Validate course fields
- Automatically generate course IDs
- Automatically set `created_at`
- Handle missing or corrupted `courses.json`
- Return JSON responses and errors

## Project Structure

```
codecrafthub/
├── app.py
├── courses.json
├── requirements.txt
└── README.md
```

| File | Description |
|------|-------------|
| `app.py` | Flask application and REST API endpoints |
| `courses.json` | Local JSON file containing course data |
| `requirements.txt` | Python dependencies |
| `README.md` | Project documentation |

## Requirements

- Windows
- Python 3.9 or newer
- Command Prompt or PowerShell
- `curl` (included with modern versions of Windows)

## Installation on Windows

### 1. Install Python

Download Python from https://www.python.org/downloads/

During installation, check **Add Python to PATH**. Then verify:

```
python --version
```

### 2. Open the project folder

```
cd C:\path\to\codecrafthub
dir
```

You should see `app.py`, `courses.json`, `requirements.txt` and `README.md`.

### 3. Create a virtual environment

```
python -m venv venv
```

### 4. Activate the virtual environment

```
venv\Scripts\activate
```

The prompt should now begin with `(venv)`.

### 5. Install dependencies

```
pip install -r requirements.txt
```

## Running the Server

```
python app.py
```

The server starts at http://127.0.0.1:5000. Keep the window open while using the API. Press `Ctrl + C` to stop it.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/courses` | Create a new course |
| GET | `/api/courses` | Get all courses |
| GET | `/api/courses/<id>` | Get one course |
| PUT | `/api/courses/<id>` | Replace an existing course |
| DELETE | `/api/courses/<id>` | Delete a course |

All request bodies must use `Content-Type: application/json`.

> **Note for PowerShell users:** Windows PowerShell 5.1 mangles escaped quotes in `curl.exe` commands. The examples below use Command Prompt (cmd) syntax. In PowerShell, save the JSON to a file (for example `course1.json`) and send it with `-d "@course1.json"`.

### 1. Create a Course

Request:

```
curl -X POST http://127.0.0.1:5000/api/courses -H "Content-Type: application/json" -d "{\"name\":\"Learn Flask\",\"description\":\"Build REST APIs with Flask\",\"target_date\":\"2026-12-31\",\"status\":\"Not Started\"}"
```

Response (`201 Created`):

```json
{
  "success": true,
  "course": {
    "id": 1,
    "name": "Learn Flask",
    "description": "Build REST APIs with Flask",
    "target_date": "2026-12-31",
    "status": "Not Started",
    "created_at": "2026-12-10T12:00:00+00:00"
  }
}
```

The actual `created_at` value depends on when the course is created.

### 2. Get All Courses

Request:

```
curl http://127.0.0.1:5000/api/courses
```

Response (`200 OK`):

```json
{
  "success": true,
  "count": 1,
  "courses": [
    {
      "id": 1,
      "name": "Learn Flask",
      "description": "Build REST APIs with Flask",
      "target_date": "2026-12-31",
      "status": "Not Started",
      "created_at": "2026-12-10T12:00:00+00:00"
    }
  ]
}
```

If no courses exist:

```json
{
  "success": true,
  "count": 0,
  "courses": []
}
```

### 3. Get One Course

Request:

```
curl http://127.0.0.1:5000/api/courses/1
```

Response (`200 OK`):

```json
{
  "success": true,
  "course": {
    "id": 1,
    "name": "Learn Flask",
    "description": "Build REST APIs with Flask",
    "target_date": "2026-12-31",
    "status": "Not Started",
    "created_at": "2026-12-10T12:00:00+00:00"
  }
}
```

Course not found (`404 Not Found`):

```
curl http://127.0.0.1:5000/api/courses/999
```

```json
{
  "success": false,
  "error": "Course not found."
}
```

### 4. Update a Course

The `PUT` endpoint replaces the course details. All course fields are required.

Request:

```
curl -X PUT http://127.0.0.1:5000/api/courses/1 -H "Content-Type: application/json" -d "{\"name\":\"Advanced Flask\",\"description\":\"Build production-ready Flask APIs\",\"target_date\":\"2027-01-15\",\"status\":\"In Progress\"}"
```

Response (`200 OK`):

```json
{
  "success": true,
  "course": {
    "id": 1,
    "name": "Advanced Flask",
    "description": "Build production-ready Flask APIs",
    "target_date": "2027-01-15",
    "status": "In Progress",
    "created_at": "2026-12-10T12:00:00+00:00"
  }
}
```

The original `id` and `created_at` values are preserved.

### 5. Delete a Course

Request:

```
curl -X DELETE http://127.0.0.1:5000/api/courses/1
```

Response (`200 OK`):

```json
{
  "success": true,
  "message": "Course deleted successfully.",
  "course": {
    "id": 1,
    "name": "Advanced Flask",
    "description": "Build production-ready Flask APIs",
    "target_date": "2027-01-15",
    "status": "In Progress",
    "created_at": "2026-12-10T12:00:00+00:00"
  }
}
```

If the course does not exist, the API returns `404 Not Found` with `"error": "Course not found."`.

## Validation Rules

Every course must contain these fields:

| Field | Rules |
|-------|-------|
| `name` | Required, non-empty string |
| `description` | Required, non-empty string |
| `target_date` | Required, valid date in `YYYY-MM-DD` format |
| `status` | Required, one of `Not Started`, `In Progress`, `Completed` |

The server generates these fields:

| Field | Description |
|-------|-------------|
| `id` | Automatically generated integer ID |
| `created_at` | Automatically generated UTC timestamp |

Valid course example:

```json
{
  "name": "Learn Flask",
  "description": "Build REST APIs with Flask",
  "target_date": "2026-12-31",
  "status": "Not Started"
}
```

Invalid target date examples: `2026-1-5`, `31-12-2026`, `December 31, 2026`, `2026/12/31`.

## Error Responses

### Missing required fields (`400 Bad Request`)

```
curl -X POST http://127.0.0.1:5000/api/courses -H "Content-Type: application/json" -d "{\"name\":\"Learn Flask\"}"
```

```json
{
  "success": false,
  "error": "Course validation failed.",
  "details": {
    "description": "This field is required.",
    "target_date": "This field is required.",
    "status": "This field is required."
  }
}
```

### Invalid status (`400 Bad Request`)

Request body:

```json
{
  "name": "Learn Flask",
  "description": "Build REST APIs with Flask",
  "target_date": "2026-12-31",
  "status": "Started"
}
```

Response:

```json
{
  "success": false,
  "error": "Course validation failed.",
  "details": {
    "status": "Status must be one of: Not Started, In Progress, Completed."
  }
}
```

### Invalid date (`400 Bad Request`)

Request body:

```json
{
  "name": "Learn Flask",
  "description": "Build REST APIs with Flask",
  "target_date": "31-12-2026",
  "status": "Not Started"
}
```

Response:

```json
{
  "success": false,
  "error": "Course validation failed.",
  "details": {
    "target_date": "Target date must be a valid date in YYYY-MM-DD format."
  }
}
```

### Invalid content type (`400 Bad Request`)

If the request does not use `Content-Type: application/json`:

```json
{
  "success": false,
  "error": "Content-Type must be application/json."
}
```

### Invalid JSON (`400 Bad Request`)

```json
{
  "success": false,
  "error": "Request body must contain valid JSON."
}
```

### Course not found (`404 Not Found`)

```json
{
  "success": false,
  "error": "Course not found."
}
```

### File storage error (`500 Internal Server Error`)

If the application cannot read or write `courses.json`:

```json
{
  "success": false,
  "error": "Unable to write to courses.json."
}
```

The exact message depends on the storage operation that failed.

## Data Storage

The API stores courses in `courses.json`.

- If the file does not exist, the application creates it with `[]`.
- If the file is empty, it is treated as an empty course list.
- If the file contains corrupted JSON, the application resets it to an empty list.

Example `courses.json`:

```json
[
  {
    "id": 1,
    "name": "Learn Flask",
    "description": "Build REST APIs with Flask",
    "target_date": "2026-12-31",
    "status": "Not Started",
    "created_at": "2026-12-10T12:00:00+00:00"
  }
]
```

## Development Notes

This project uses Flask's built-in development server (`python app.py`), which runs locally at http://127.0.0.1:5000.

The application is intended for development and learning. For production use, deploy it with a production WSGI server and use a database instead of a local JSON file.

## Web Dashboard

The project includes a single-page dashboard (`dashboard.html`) for adding, editing, and deleting courses from the browser. It uses plain HTML, CSS, and JavaScript and talks to the API above.

### Run the dashboard

1. Start the API:

   ```
   python app.py
   ```

2. In a second terminal window, serve the dashboard:

   ```
   python -m http.server 8000
   ```

3. Open http://127.0.0.1:8000/dashboard.html in your browser.

The API uses Flask-CORS so the dashboard, served from a different port, is allowed to call it. Flask-CORS is installed with `pip install -r requirements.txt`.
