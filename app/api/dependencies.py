from fastapi import Request, HTTPException, status, Depends

def get_current_user(request: Request) -> dict:
    user = getattr(request.state, 'user', None)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    return user

async def get_user_id(user: dict = Depends(get_current_user)) -> str:
    return user.get('uid')