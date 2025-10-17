# MoneyMate API

## Project Overview

This repository contains the backend API for the MoneyMate MVP. It is a FastAPI application that provides a secure and scalable foundation for a personal finance management application. The API handles user authentication via email-based OTP, account management, and transaction tracking.

## Tech Stack

- **Framework**: FastAPI
- **Database**: Google Cloud Firestore
- **Authentication**: Email OTP (SMTP) + Firebase JWT
- **Architecture**: Clean Architecture with Dependency Injection
- **Email Service**: SMTP (e.g., Gmail, SendGrid)
- **Testing**: Pytest, HTTpx, Pytest-Cov

## Environment Setup

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd moneymate-backend
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    python3 -m venv .venv
    source .venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up environment variables:**
    Create a `.env` file in the root of the project and populate it with the following variables. See `.env.example` for a template.

    ```
    FIREBASE_CREDENTIALS_PATH=serviceAccountKey.json
    FIREBASE_PROJECT_ID=your-firebase-project-id
    SMTP_HOST=smtp.example.com
    SMTP_PORT=465
    SMTP_USER=your-email@example.com
    SMTP_PASS=your-email-password
    APP_ENV=development
    ```

5.  **Firebase Credentials:**
    Place your Firebase `serviceAccountKey.json` file in the root of the project.

## Running the Application

To run the FastAPI application, use the following command:

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`.

## Running Tests

To run the test suite, use the following command:

```bash
pytest -v --cov=app
```

## API Documentation

Once the application is running, API documentation is available at the following endpoints:

-   **Swagger UI**: `http://localhost:8000/docs`
-   **ReDoc**: `http://localhost:8000/redoc`

## Security Notes

-   **OTP Hashing**: OTPs are hashed using bcrypt before being stored in the database.
-   **JWT Verification**: All protected routes require a valid Firebase JWT.
-   **Encrypted App Lock PIN**: The user's app lock PIN is encrypted before being stored.
-   **Rate Limiting**: (To be implemented) Rate limiting should be added to the OTP sending endpoint to prevent abuse.