from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from app.services import auth_service

router = APIRouter()


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    """
    Register a new user.
    
    Checks for existing email/username, creates a new user record, 
    and returns an access token.
    """
    # Optimization: These checks could be moved inside auth_service.register_user
    # to be handled within a single database transaction/try-block.
    # Check if user already exists
    if auth_service.get_user_by_email(db, data.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists",
        )
    if auth_service.get_user_by_username(db, data.username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this username already exists",
        )

    user = auth_service.register_user(db, data)
    token = auth_service.create_token_for_user(user)
    return TokenResponse(access_token=token)


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    """
    Authenticate a user and return a token.
    """
    user = auth_service.authenticate_user(db, data.email, data.password)
    if not user:
        # Using a generic message here is excellent for security 
        # to prevent account discovery.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )

    token = auth_service.create_token_for_user(user)
    return TokenResponse(access_token=token)
