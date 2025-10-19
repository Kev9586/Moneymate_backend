# MoneyMate API Reference

This document provides a complete reference for the MoneyMate API.

## Authentication

### POST /api/v1/auth/signup

**Purpose:** Initiates the user signup process by sending an OTP to the user's email.

**Request Schema:**

```json
{
  "email": "user@example.com",
  "password": "strongpassword",
  "username": "testuser",
  "phone_number": "1234567890"
}
```

**Response:**

```json
{
  "message": "OTP sent for verification."
}
```

**Errors:**

*   `409 Conflict`: If the email or phone number is already registered.

### POST /api/v1/auth/signup/verify

**Purpose:** Verifies the OTP and creates a new user.

**Request Schema:**

```json
{
  "email": "user@example.com",
  "otp": "123456"
}
```

**Response:**

```json
{
  "token": "<custom_jwt_token>"
}
```

**Errors:**

*   `400 Bad Request`: If the OTP is invalid or expired.

### POST /api/v1/auth/login

**Purpose:** Authenticates the user and returns a custom JWT token.

**Request Schema:**

```json
{
  "email": "user@example.com",
  "password": "strongpassword"
}
```

**Response:**

```json
{
  "token": "<custom_jwt_token>"
}
```

**Errors:**

*   `401 Unauthorized`: If the email or password is incorrect.
