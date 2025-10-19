# MoneyMate Backend Architecture

This document provides a high-level overview of the MoneyMate backend architecture.

## Folder Structure

The project follows a modular structure to separate concerns and improve maintainability.

```
app/
 ├── api/
 │   ├── routes/           # All API route files
 │   ├── middleware/       # Custom middleware
 │   └── dependencies.py   # API dependencies
 ├── core/              # Config, security, constants, utils
 │   ├── config.py         # Pydantic settings
 │   ├── exceptions.py     # Custom exceptions
 │   ├── firebase.py       # Firebase Admin SDK initialization
 │   ├── models.py         # Pydantic models
 │   └── utils.py          # Utility functions
 ├── repositories/      # Data access layer
 │   ├── account_repository.py
 │   ├── transaction_repository.py
 │   └── user_repository.py
 ├── services/          # Business logic
 │   ├── auth_service.py
 │   ├── account_service.py
 │   ├── transaction_service.py
 │   └── report_service.py
 ├── main.py            # FastAPI app entrypoint
 └── __init__.py
```

## Authentication Flow

The authentication flow uses Firebase Authentication and custom JWT tokens.

1.  **Signup Request:** The user provides their email, password, and other details.
2.  **OTP Verification:** An OTP is sent to the user's email. The user submits the OTP to verify their email.
3.  **User Creation:** Upon successful OTP verification, a new user is created in Firebase Authentication and a corresponding user document is created in Firestore.
4.  **Custom Token:** A custom JWT token is generated and sent to the client.
5.  **Firebase ID Token:** The client exchanges the custom token for a Firebase ID token.
6.  **Authenticated Requests:** The client sends the Firebase ID token in the `Authorization` header for all authenticated requests.

## Firebase Integration

The backend uses the Firebase Admin SDK to interact with Firebase services.

*   **Firebase Authentication:** Used for user management and authentication.
*   **Firestore:** Used as the primary database for storing user data, accounts, transactions, etc.

The Firebase Admin SDK is initialized once when the application starts. The service account credentials are loaded from the `serviceAccountKey.json` file, which should be kept secure and not committed to the repository.
