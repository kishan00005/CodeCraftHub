import json
import os
from datetime import date, datetime, timezone

from flask import Flask, jsonify, request
from flask_cors import CORS


# Create the Flask application.
app = Flask(__name__)
CORS(app)

# Store courses.json in the same folder as this app.py file.
DATA_FILE = os.path.join(os.path.dirname(__file__), "courses.json")

# Allowed course status values.
VALID_STATUSES = {
    "Not Started",
    "In Progress",
    "Completed",
}


class CourseFileError(Exception):
    """Raised when courses.json cannot be read or written."""


def load_courses():
    """
    Load courses from courses.json.

    If the file does not exist, it is created with an empty list.
    If the file contains invalid JSON, it is reset to an empty list.
    """
    try:
        # Create courses.json automatically if it does not exist.
        if not os.path.exists(DATA_FILE):
            with open(DATA_FILE, "w", encoding="utf-8") as file:
                json.dump([], file, indent=2)

            return []

        # Read the existing JSON file.
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            contents = file.read().strip()

        # Treat an empty file as an empty list.
        if not contents:
            return []

        try:
            courses = json.loads(contents)

        except json.JSONDecodeError:
            # Reset a corrupted file to an empty list.
            courses = []

            with open(DATA_FILE, "w", encoding="utf-8") as file:
                json.dump(courses, file, indent=2)

            return courses

        # The top-level JSON value must be a list.
        if not isinstance(courses, list):
            raise CourseFileError(
                "courses.json must contain a JSON list."
            )

        return courses

    except OSError as error:
        raise CourseFileError(
            "Unable to read or create courses.json."
        ) from error


def save_courses(courses):
    """
    Save the complete course list to courses.json.
    """
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump(courses, file, indent=2)
            file.write("\n")

    except OSError as error:
        raise CourseFileError(
            "Unable to write to courses.json."
        ) from error


def get_next_id(courses):
    """
    Return the next available course ID.

    IDs start at 1 and increase based on the highest existing ID.
    """
    if not courses:
        return 1

    existing_ids = [
        course.get("id")
        for course in courses
        if isinstance(course, dict)
        and isinstance(course.get("id"), int)
        and not isinstance(course.get("id"), bool)
    ]

    return max(existing_ids, default=0) + 1


def error_response(message, status_code, details=None):
    """
    Return a consistent JSON error response.
    """
    response = {
        "success": False,
        "error": message,
    }

    if details:
        response["details"] = details

    return jsonify(response), status_code


def get_json_body():
    """
    Read the request body as JSON.

    Returns:
        tuple: (data, error_response)
    """
    if not request.is_json:
        return None, error_response(
            "Content-Type must be application/json.",
            400,
        )

    data = request.get_json(silent=True)

    if data is None:
        return None, error_response(
            "Request body must contain valid JSON.",
            400,
        )

    if not isinstance(data, dict):
        return None, error_response(
            "Request body must be a JSON object.",
            400,
        )

    return data, None


def validate_course_data(data):
    """
    Validate course input data.

    Returns:
        tuple: (cleaned_data, errors)
    """
    errors = {}

    required_fields = [
        "name",
        "description",
        "target_date",
        "status",
    ]

    allowed_fields = set(required_fields)

    # Check for missing fields.
    for field in required_fields:
        if field not in data:
            errors[field] = "This field is required."

    # Reject fields that are not part of the course model.
    for field in data:
        if field not in allowed_fields:
            errors[field] = "This field is not allowed."

    # Validate name.
    if "name" in data:
        if not isinstance(data["name"], str):
            errors["name"] = "Name must be a string."
        elif not data["name"].strip():
            errors["name"] = "Name cannot be empty."

    # Validate description.
    if "description" in data:
        if not isinstance(data["description"], str):
            errors["description"] = "Description must be a string."
        elif not data["description"].strip():
            errors["description"] = "Description cannot be empty."

    # Validate target_date using the YYYY-MM-DD format.
    if "target_date" in data:
        target_date = data["target_date"]

        if not isinstance(target_date, str):
            errors["target_date"] = (
                "Target date must use YYYY-MM-DD format."
            )
        else:
            try:
                parsed_date = date.fromisoformat(target_date)

                # Reject formats such as 2026-1-5.
                if parsed_date.isoformat() != target_date:
                    raise ValueError

            except ValueError:
                errors["target_date"] = (
                    "Target date must be a valid date in YYYY-MM-DD format."
                )

    # Validate status.
    if "status" in data:
        if data["status"] not in VALID_STATUSES:
            errors["status"] = (
                "Status must be one of: "
                "Not Started, In Progress, Completed."
            )

    if errors:
        return {}, errors

    # Return cleaned values after validation.
    cleaned_data = {
        "name": data["name"].strip(),
        "description": data["description"].strip(),
        "target_date": data["target_date"],
        "status": data["status"],
    }

    return cleaned_data, {}


def find_course_index(courses, course_id):
    """
    Find a course's position in the list by its ID.

    Returns None when the course cannot be found.
    """
    return next(
        (
            index
            for index, course in enumerate(courses)
            if course.get("id") == course_id
        ),
        None,
    )


@app.errorhandler(CourseFileError)
def handle_course_file_error(error):
    """Return a JSON response for file read/write errors."""
    return error_response(str(error), 500)


@app.route("/api/courses", methods=["POST"])
def create_course():
    """
    Create a new course.

    POST /api/courses
    """
    data, error = get_json_body()

    if error:
        return error

    course_data, errors = validate_course_data(data)

    if errors:
        return error_response(
            "Course validation failed.",
            400,
            errors,
        )

    courses = load_courses()

    new_course = {
        "id": get_next_id(courses),
        "name": course_data["name"],
        "description": course_data["description"],
        "target_date": course_data["target_date"],
        "status": course_data["status"],
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    courses.append(new_course)
    save_courses(courses)

    return jsonify(
        {
            "success": True,
            "course": new_course,
        }
    ), 201


@app.route("/api/courses", methods=["GET"])
def get_all_courses():
    """
    Return all courses.

    GET /api/courses
    """
    courses = load_courses()

    return jsonify(
        {
            "success": True,
            "count": len(courses),
            "courses": courses,
        }
    ), 200


@app.route("/api/courses/<int:course_id>", methods=["GET"])
def get_course(course_id):
    """
    Return one course by ID.

    GET /api/courses/<id>
    """
    courses = load_courses()
    course_index = find_course_index(courses, course_id)

    if course_index is None:
        return error_response("Course not found.", 404)

    return jsonify(
        {
            "success": True,
            "course": courses[course_index],
        }
    ), 200


@app.route("/api/courses/<int:course_id>", methods=["PUT"])
def update_course(course_id):
    """
    Update an existing course.

    PUT /api/courses/<id>
    """
    data, error = get_json_body()

    if error:
        return error

    course_data, errors = validate_course_data(data)

    if errors:
        return error_response(
            "Course validation failed.",
            400,
            errors,
        )

    courses = load_courses()
    course_index = find_course_index(courses, course_id)

    if course_index is None:
        return error_response("Course not found.", 404)

    existing_course = courses[course_index]

    # Keep the original ID and creation timestamp.
    updated_course = {
        "id": course_id,
        "name": course_data["name"],
        "description": course_data["description"],
        "target_date": course_data["target_date"],
        "status": course_data["status"],
        "created_at": existing_course.get(
            "created_at",
            datetime.now(timezone.utc).isoformat(),
        ),
    }

    courses[course_index] = updated_course
    save_courses(courses)

    return jsonify(
        {
            "success": True,
            "course": updated_course,
        }
    ), 200


@app.route("/api/courses/<int:course_id>", methods=["DELETE"])
def delete_course(course_id):
    """
    Delete a course by ID.

    DELETE /api/courses/<id>
    """
    courses = load_courses()
    course_index = find_course_index(courses, course_id)

    if course_index is None:
        return error_response("Course not found.", 404)

    deleted_course = courses.pop(course_index)
    save_courses(courses)

    return jsonify(
        {
            "success": True,
            "message": "Course deleted successfully.",
            "course": deleted_course,
        }
    ), 200


if __name__ == "__main__":
    # Ensure courses.json exists when the application starts.
    try:
        load_courses()
        print("courses.json is ready.")

    except CourseFileError as error:
        print(f"Startup error: {error}")

    # Start the Flask development server.
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
    )