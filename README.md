\# CodeCraftHub Flask API



CodeCraftHub is a Flask-based REST API for managing courses. It supports creating, viewing, updating, and deleting courses.



Course data is stored locally in a `courses.json` file, so no external database is required.



\## Features



\- Create courses

\- List all courses

\- View one course

\- Update courses

\- Delete courses

\- Validate course fields

\- Automatically generate course IDs

\- Automatically set `created\_at`

\- Handle missing or corrupted `courses.json`

\- Return JSON responses and errors



\## Project Structure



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



\## Requirements



\- Windows

\- Python 3.9 or newer

\- Command Prompt or PowerShell

\- `curl` (included with modern versions of Windows)



\## Installation on Windows



\### 1. Install Python



Download Python from https://www.python.org/downloads/



During installation, check \*\*Add Python to PATH\*\*. Then verify:



```

python --version

```



\### 2. Open the project folder



```

cd C:\\path\\to\\codecrafthub

dir

```



You should see `app.py`, `courses.json`, `requirements.txt` and `README.md`.



\### 3. Create a virtual environment



```

python -m venv venv

```



\### 4. Activate the virtual environment



```

venv\\Scripts\\activate

```



The prompt should now begin with `(venv)`.



\### 5. Install dependencies



```

pip install -r requirements.txt

```



\## Running the Server



```

python app.py

```



The server starts at http://127.0.0.1:5000. Keep the window open while using the API. Press `Ctrl + C` to stop it.



\## API Endpoints



| Method | Endpoint | Description |

|--------|----------|-------------|

| POST | `/api/courses` | Create a new course |

| GET | `/api/courses` | Get all courses |

| GET | `/api/courses/<id>` | Get one course |

| PUT | `/api/courses/<id>` | Replace an existing course |

| DELETE | `/api/courses/<id>` | Delete a course |



All request bodies must use `Content-Type: application/json`.



> \*\*Note for PowerShell users:\*\* Windows PowerShell 5.1 mangles escaped quotes in `curl.exe` commands. The examples below use Command Prompt (cmd) syntax. In PowerShell, save the JSON to a file (for example `course1.json`) and send it with `-d "@course1.json"`.



\### 1. Create a Course



Request:



```

curl -X POST http://127.0.0.1:5000/api/courses -H "Content-Type: application/json" -d "{\\"name\\":\\"Learn Flask\\",\\"description\\":\\"Build REST APIs with Flask\\",\\"target\_date\\":\\"2026-12-31\\",\\"status\\":\\"Not Started\\"}"

```



Response (`201 Created`):



```json

{

&#x20; "success": true,

&#x20; "course": {

&#x20;   "id": 1,

&#x20;   "name": "Learn Flask",

&#x20;   "description": "Build REST APIs with Flask",

&#x20;   "target\_date": "2026-12-31",

&#x20;   "status": "Not Started",

&#x20;   "created\_at": "2026-12-10T12:00:00+00:00"

&#x20; }

}

```



The actual `created\_at` value depends on when the course is created.



\### 2. Get All Courses



Request:



```

curl http://127.0.0.1:5000/api/courses

```



Response (`200 OK`):



```json

{

&#x20; "success": true,

&#x20; "count": 1,

&#x20; "courses": \[

&#x20;   {

&#x20;     "id": 1,

&#x20;     "name": "Learn Flask",

&#x20;     "description": "Build REST APIs with Flask",

&#x20;     "target\_date": "2026-12-31",

&#x20;     "status": "Not Started",

&#x20;     "created\_at": "2026-12-10T12:00:00+00:00"

&#x20;   }

&#x20; ]

}

```



If no courses exist:



```json

{

&#x20; "success": true,

&#x20; "count": 0,

&#x20; "courses": \[]

}

```



\### 3. Get One Course



Request:



```

curl http://127.0.0.1:5000/api/courses/1

```



Response (`200 OK`):



```json

{

&#x20; "success": true,

&#x20; "course": {

&#x20;   "id": 1,

&#x20;   "name": "Learn Flask",

&#x20;   "description": "Build REST APIs with Flask",

&#x20;   "target\_date": "2026-12-31",

&#x20;   "status": "Not Started",

&#x20;   "created\_at": "2026-12-10T12:00:00+00:00"

&#x20; }

}

```



Course not found (`404 Not Found`):



```

curl http://127.0.0.1:5000/api/courses/999

```



```json

{

&#x20; "success": false,

&#x20; "error": "Course not found."

}

```



\### 4. Update a Course



The `PUT` endpoint replaces the course details. All course fields are required.



Request:



```

curl -X PUT http://127.0.0.1:5000/api/courses/1 -H "Content-Type: application/json" -d "{\\"name\\":\\"Advanced Flask\\",\\"description\\":\\"Build production-ready Flask APIs\\",\\"target\_date\\":\\"2027-01-15\\",\\"status\\":\\"In Progress\\"}"

```



Response (`200 OK`):



```json

{

&#x20; "success": true,

&#x20; "course": {

&#x20;   "id": 1,

&#x20;   "name": "Advanced Flask",

&#x20;   "description": "Build production-ready Flask APIs",

&#x20;   "target\_date": "2027-01-15",

&#x20;   "status": "In Progress",

&#x20;   "created\_at": "2026-12-10T12:00:00+00:00"

&#x20; }

}

```



The original `id` and `created\_at` values are preserved.



\### 5. Delete a Course



Request:



```

curl -X DELETE http://127.0.0.1:5000/api/courses/1

```



Response (`200 OK`):



```json

{

&#x20; "success": true,

&#x20; "message": "Course deleted successfully.",

&#x20; "course": {

&#x20;   "id": 1,

&#x20;   "name": "Advanced Flask",

&#x20;   "description": "Build production-ready Flask APIs",

&#x20;   "target\_date": "2027-01-15",

&#x20;   "status": "In Progress",

&#x20;   "created\_at": "2026-12-10T12:00:00+00:00"

&#x20; }

}

```



If the course does not exist, the API returns `404 Not Found` with `"error": "Course not found."`.



\## Validation Rules



Every course must contain these fields:



| Field | Rules |

|-------|-------|

| `name` | Required, non-empty string |

| `description` | Required, non-empty string |

| `target\_date` | Required, valid date in `YYYY-MM-DD` format |

| `status` | Required, one of `Not Started`, `In Progress`, `Completed` |



The server generates these fields:



| Field | Description |

|-------|-------------|

| `id` | Automatically generated integer ID |

| `created\_at` | Automatically generated UTC timestamp |



Valid course example:



```json

{

&#x20; "name": "Learn Flask",

&#x20; "description": "Build REST APIs with Flask",

&#x20; "target\_date": "2026-12-31",

&#x20; "status": "Not Started"

}

```



Invalid target date examples: `2026-1-5`, `31-12-2026`, `December 31, 2026`, `2026/12/31`.



\## Error Responses



\### Missing required fields (`400 Bad Request`)



```

curl -X POST http://127.0.0.1:5000/api/courses -H "Content-Type: application/json" -d "{\\"name\\":\\"Learn Flask\\"}"

```



```json

{

&#x20; "success": false,

&#x20; "error": "Course validation failed.",

&#x20; "details": {

&#x20;   "description": "This field is required.",

&#x20;   "target\_date": "This field is required.",

&#x20;   "status": "This field is required."

&#x20; }

}

```



\### Invalid status (`400 Bad Request`)



Request body:



```json

{

&#x20; "name": "Learn Flask",

&#x20; "description": "Build REST APIs with Flask",

&#x20; "target\_date": "2026-12-31",

&#x20; "status": "Started"

}

```



Response:



```json

{

&#x20; "success": false,

&#x20; "error": "Course validation failed.",

&#x20; "details": {

&#x20;   "status": "Status must be one of: Not Started, In Progress, Completed."

&#x20; }

}

```



\### Invalid date (`400 Bad Request`)



Request body:



```json

{

&#x20; "name": "Learn Flask",

&#x20; "description": "Build REST APIs with Flask",

&#x20; "target\_date": "31-12-2026",

&#x20; "status": "Not Started"

}

```



Response:



```json

{

&#x20; "success": false,

&#x20; "error": "Course validation failed.",

&#x20; "details": {

&#x20;   "target\_date": "Target date must be a valid date in YYYY-MM-DD format."

&#x20; }

}

```



\### Invalid content type (`400 Bad Request`)



If the request does not use `Content-Type: application/json`:



```json

{

&#x20; "success": false,

&#x20; "error": "Content-Type must be application/json."

}

```



\### Invalid JSON (`400 Bad Request`)



```json

{

&#x20; "success": false,

&#x20; "error": "Request body must contain valid JSON."

}

```



\### Course not found (`404 Not Found`)



```json

{

&#x20; "success": false,

&#x20; "error": "Course not found."

}

```



\### File storage error (`500 Internal Server Error`)



If the application cannot read or write `courses.json`:



```json

{

&#x20; "success": false,

&#x20; "error": "Unable to write to courses.json."

}

```



The exact message depends on the storage operation that failed.



\## Data Storage



The API stores courses in `courses.json`.



\- If the file does not exist, the application creates it with `\[]`.

\- If the file is empty, it is treated as an empty course list.

\- If the file contains corrupted JSON, the application resets it to an empty list.



Example `courses.json`:



```json

\[

&#x20; {

&#x20;   "id": 1,

&#x20;   "name": "Learn Flask",

&#x20;   "description": "Build REST APIs with Flask",

&#x20;   "target\_date": "2026-12-31",

&#x20;   "status": "Not Started",

&#x20;   "created\_at": "2026-12-10T12:00:00+00:00"

&#x20; }

]

```



\## Development Notes



This project uses Flask's built-in development server (`python app.py`), which runs locally at http://127.0.0.1:5000.



The application is intended for development and learning. For production use, deploy it with a production WSGI server and use a database instead of a local JSON file.

