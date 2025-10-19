# MoneyMate Backend

This is the backend for the MoneyMate MVP, a personal finance management application.

## Features

*   User signup and authentication with OTP verification
*   Account management
*   Transaction management
*   Reporting and insights

## Tech Stack

*   FastAPI
*   Firebase (Authentication and Firestore)
*   Pydantic
*   Uvicorn

## Project Setup

1.  **Clone the repository:**

    ```bash
    git clone https://github.com/your-username/Moneymate_backend.git
    cd Moneymate_backend
    ```

2.  **Create a virtual environment and install dependencies:**

    ```bash
    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    ```

3.  **Set up environment variables:**

    Create a `.env` file in the root directory and add the following environment variables:

    ```
    # Firebase
    FIREBASE_SERVICE_ACCOUNT_KEY_PATH="/path/to/your/serviceAccountKey.json"

    # SMTP
    SMTP_HOST="your-smtp-host"
    SMTP_PORT=587
    SMTP_USER="your-smtp-user"
    SMTP_PASS="your-smtp-password"

    # JWT
    JWT_SECRET="your-jwt-secret"
    ```

4.  **Run the server:**

    ```bash
    uvicorn app.main:app --reload
    ```

## Folder Structure

See [docs/architecture.md](docs/architecture.md) for a detailed explanation of the project structure.

## API Reference

See [docs/api_reference.md](docs/api_reference.md) for a complete API reference.

## 🧪 API Testing Guide

A comprehensive guide to setting up and running the automated integration test suite can be found in the [API Testing Guide](./docs/api_testing_guide.md).

This suite uses `pytest` and the local Firebase Firestore emulator to validate the API endpoints. Please note that authentication flows (like OTP verification) are not tested automatically and should be verified manually.
