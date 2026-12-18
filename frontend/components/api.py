import requests
import os
import streamlit as st

try:
    API_BASE_URL = st.secrets["API_BASE_URL"]
except Exception:
    API_BASE_URL = os.getenv(
        "CLAIMSENSE_API_URL",
        "https://hxdfkbrm-8000.inc1.devtunnels.ms/api/v1"
    )

API_BASE_URL = API_BASE_URL.rstrip("/")
REQUEST_TIMEOUT = 30


class APIError(Exception):
    """Raised when the backend request fails."""
    pass


def make_request(method, endpoint, payload=None):

    url = f"{API_BASE_URL}{endpoint}"

    try:
        response = requests.request(
            method=method,
            url=url,
            json=payload,
            timeout=REQUEST_TIMEOUT
        )

    except requests.exceptions.ConnectionError:
        raise APIError(
            "Cannot connect to the backend. "
            "Check whether the backend server is running."
        )

    except requests.exceptions.Timeout:
        raise APIError(
            "The backend took too long to respond. Please try again."
        )

    except requests.exceptions.RequestException as error:
        raise APIError(f"Request failed: {str(error)}")

    # Read the response
    try:
        data = response.json()

    except ValueError:
        raise APIError(
            f"Backend returned an invalid response. "
            f"HTTP status: {response.status_code}"
        )

    # Handle HTTP errors
    if not response.ok:

        error_message = data.get(
            "error", {}
        ).get(
            "message",
            f"Backend request failed with status {response.status_code}."
        )

        raise APIError(error_message)

    # Handle application-level errors
    if data.get("success") is False:

        error_message = data.get(
            "error", {}
        ).get(
            "message",
            "The backend could not complete the request."
        )

        raise APIError(error_message)

    return data


def review_claim(claim_payload):

    return make_request(
        "POST",
        "/claims/review",
        claim_payload
    )


def get_claim(claim_id):

    return make_request(
        "GET",
        f"/claims/{claim_id}"
    )


def submit_feedback(feedback_payload):

    return make_request(
        "POST",
        "/feedback",
        feedback_payload
    )
def retry_feedback_sync(feedback_id):
    return make_request(
        "POST",
        f"/feedback/{feedback_id}/retry-sync"
    )