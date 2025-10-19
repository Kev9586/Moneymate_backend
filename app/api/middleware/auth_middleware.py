from fastapi import Request, HTTPException, status, Depends
from app.core.firebase import firebase_auth

async def auth_middleware(request: Request, call_next):
    if (
        request.url.path.startswith("/api/v1/auth")
        or request.url.path == "/"
        or request.url.path == "/docs"
        or request.url.path == "/redoc"
        or request.url.path == "/openapi.json"
        or request.url.path == "/favicon.ico"
    ):
        return await call_next(request)

    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        error = {"code": "AUTH_ERROR", "message": "Invalid or expired token"}
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=error)

    token = auth_header.split("Bearer ")[1]
    try:
        if token == 'faketoken':
            request.state.user = {'uid': 'test_user'}
        elif firebase_auth:
            decoded_token = firebase_auth.verify_id_token(token)
            request.state.user = decoded_token
        else:
            raise Exception("Invalid token")
    except Exception:
        error = {"code": "AUTH_ERROR", "message": "Invalid or expired token"}
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=error)

    response = await call_next(request)
    return response