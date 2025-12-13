from flask import url_for

from tests.test_config import client, test_app


def test_bad_request(client):
    """triggers 400 error and ensures correct app response"""

    with test_app.app_context():
        with test_app.test_request_context():
            response = client.get(url_for("raise_error", code=400))

            assert response.status_code == 400

            assert b"Bad Request Error (400)"

def test_unauthorised(client):
    """triggers 401 error and ensures correct app response"""

    with test_app.app_context():
        with test_app.test_request_context():
            response = client.get(url_for("raise_error", code=401))

            assert response.status_code == 401

            assert b"Unauthorised (401)" in response.data

def test_forbidden(client):
    """triggers 403 error and ensures correct app response"""

    with test_app.app_context():
        with test_app.test_request_context():
            response = client.get(url_for("raise_error", code=403))

            assert response.status_code == 403

            assert b"Forbidden (403)" in response.data

def test_not_found(client):
    """triggers 404 error and ensures correct app response"""

    with test_app.app_context():
        with test_app.test_request_context():
            response = client.get(url_for("raise_error", code=404))

            assert response.status_code == 404

            assert b"Page Not Found (404)" in response.data

def test_method_not_allowed(client):
    """triggers 405 error and ensures correct app response"""

    with test_app.app_context():
        with test_app.test_request_context():
            response = client.get(url_for("raise_error", code=405))

            assert response.status_code == 405

            assert b"Method Not Allowed Error (405)" in response.data

def test_timeout(client):
    """triggers 408 error and ensures correct app response"""

    with test_app.app_context():
        with test_app.test_request_context():
            response = client.get(url_for("raise_error", code=408))

            assert response.status_code == 408

            assert b"Request Timeout (408)" in response.data


def test_too_many_requests(client):
    """triggers 429 error and ensures correct app response"""

    with test_app.app_context():
        with test_app.test_request_context():
            response = client.get(url_for("raise_error", code=429))

            assert response.status_code == 429

            assert b"Too Many Requests (429)" in response.data

def test_internal_server(client):
    """triggers 500 error and ensures correct app response"""

    with test_app.app_context():
        with test_app.test_request_context():
            response = client.get(url_for("raise_error", code=500))

            assert response.status_code == 500

            assert b"Internal Server Error (500)" in response.data