import pytest

import app as app_module


@pytest.fixture
def client(tmp_path, monkeypatch):
    """
    Create a Flask test client using a temporary data file.
    """
    temporary_data_file = tmp_path / "courses.json"
    temporary_data_file.write_text("[]", encoding="utf-8")

    # Replace the real courses.json path for this test.
    monkeypatch.setattr(
        app_module,
        "DATA_FILE",
        str(temporary_data_file),
    )

    app_module.app.config.update(TESTING=True)

    with app_module.app.test_client() as test_client:
        yield test_client


def valid_course():
    """Return valid course data."""
    return {
        "name": "Learn Flask",
        "description": "Build REST APIs with Flask",
        "target_date": "2026-12-31",
        "status": "Not Started",
    }


def create_course(client):
    """Create a course and return the response course."""
    response = client.post(
        "/api/courses",
        json=valid_course(),
    )

    assert response.status_code == 201

    return response.get_json()["course"]


def test_create_course(client):
    response = client.post(
        "/api/courses",
        json=valid_course(),
    )

    assert response.status_code == 201

    data = response.get_json()

    assert data["success"] is True
    assert data["course"]["id"] == 1
    assert data["course"]["name"] == "Learn Flask"
    assert data["course"]["description"] == (
        "Build REST APIs with Flask"
    )
    assert data["course"]["target_date"] == "2026-12-31"
    assert data["course"]["status"] == "Not Started"
    assert "created_at" in data["course"]


def test_list_courses(client):
    create_course(client)

    response = client.get("/api/courses")

    assert response.status_code == 200

    data = response.get_json()

    assert data["success"] is True
    assert data["count"] == 1
    assert len(data["courses"]) == 1
    assert data["courses"][0]["id"] == 1


def test_list_courses_with_no_courses(client):
    response = client.get("/api/courses")

    assert response.status_code == 200

    data = response.get_json()

    assert data["success"] is True
    assert data["count"] == 0
    assert data["courses"] == []


def test_get_course(client):
    course = create_course(client)

    response = client.get(
        f"/api/courses/{course['id']}"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["success"] is True
    assert data["course"]["id"] == course["id"]
    assert data["course"]["name"] == "Learn Flask"


def test_update_course(client):
    course = create_course(client)
    original_created_at = course["created_at"]

    updated_course = {
        "name": "Advanced Flask",
        "description": "Build production Flask APIs",
        "target_date": "2027-01-15",
        "status": "In Progress",
    }

    response = client.put(
        f"/api/courses/{course['id']}",
        json=updated_course,
    )

    assert response.status_code == 200

    data = response.get_json()
    result = data["course"]

    assert data["success"] is True
    assert result["id"] == course["id"]
    assert result["name"] == "Advanced Flask"
    assert result["description"] == (
        "Build production Flask APIs"
    )
    assert result["target_date"] == "2027-01-15"
    assert result["status"] == "In Progress"

    # Updating must preserve the original creation timestamp.
    assert result["created_at"] == original_created_at


def test_delete_course(client):
    course = create_course(client)

    response = client.delete(
        f"/api/courses/{course['id']}"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["success"] is True
    assert data["message"] == "Course deleted successfully."
    assert data["course"]["id"] == course["id"]

    # Confirm that the course was actually deleted.
    get_response = client.get(
        f"/api/courses/{course['id']}"
    )

    assert get_response.status_code == 404


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("name", ""),
        ("description", ""),
        ("target_date", "31-12-2026"),
        ("status", "Started"),
    ],
)
def test_create_course_with_invalid_input(
    client,
    field,
    value,
):
    payload = valid_course()
    payload[field] = value

    response = client.post(
        "/api/courses",
        json=payload,
    )

    assert response.status_code == 400

    data = response.get_json()

    assert data["success"] is False
    assert data["error"] == "Course validation failed."
    assert field in data["details"]


def test_create_course_with_missing_fields(client):
    response = client.post(
        "/api/courses",
        json={
            "name": "Learn Flask",
        },
    )

    assert response.status_code == 400

    data = response.get_json()

    assert data["success"] is False
    assert data["error"] == "Course validation failed."
    assert "description" in data["details"]
    assert "target_date" in data["details"]
    assert "status" in data["details"]


def test_create_course_with_invalid_content_type(client):
    response = client.post(
        "/api/courses",
        data="not JSON",
        content_type="text/plain",
    )

    assert response.status_code == 400

    data = response.get_json()

    assert data["success"] is False
    assert data["error"] == (
        "Content-Type must be application/json."
    )


def test_create_course_with_invalid_json(client):
    response = client.post(
        "/api/courses",
        data='{"name": ',
        content_type="application/json",
    )

    assert response.status_code == 400

    data = response.get_json()

    assert data["success"] is False
    assert data["error"] == (
        "Request body must contain valid JSON."
    )


@pytest.mark.parametrize(
    "method",
    ["get", "put", "delete"],
)
def test_nonexistent_course_id(client, method):
    if method == "get":
        response = client.get("/api/courses/999")

    elif method == "put":
        response = client.put(
            "/api/courses/999",
            json=valid_course(),
        )

    else:
        response = client.delete("/api/courses/999")

    assert response.status_code == 404

    data = response.get_json()

    assert data["success"] is False
    assert data["error"] == "Course not found."


def test_empty_data_file(client, tmp_path, monkeypatch):
    """
    Verify that an empty courses.json is treated as no courses.
    """
    empty_data_file = tmp_path / "empty_courses.json"
    empty_data_file.write_text("", encoding="utf-8")

    monkeypatch.setattr(
        app_module,
        "DATA_FILE",
        str(empty_data_file),
    )

    response = client.get("/api/courses")

    assert response.status_code == 200

    data = response.get_json()

    assert data["success"] is True
    assert data["count"] == 0
    assert data["courses"] == []


def test_missing_data_file_is_created(client, tmp_path, monkeypatch):
    """
    Verify that a missing courses.json is created automatically.
    """
    missing_data_file = tmp_path / "new_courses.json"

    monkeypatch.setattr(
        app_module,
        "DATA_FILE",
        str(missing_data_file),
    )

    response = client.get("/api/courses")

    assert response.status_code == 200
    assert missing_data_file.exists()

    data = response.get_json()

    assert data["success"] is True
    assert data["count"] == 0
    assert data["courses"] == []
