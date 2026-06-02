from fastapi import APIRouter, HTTPException, Query, Response, status
from typing import Optional

from app.schemas.user_schema import UserCreate, UserInDB, UserResponse

router = APIRouter(prefix="/users", tags=["Users"])

# ── In-memory "database" ───────────────────────────────────────────────────────
_users: list[UserInDB] = [
    UserInDB(id=1, name="Carlos Mendoza", email="carlos@devicesystems.com", role="admin",    is_active=True),
    UserInDB(id=2, name="Laura Gómez",    email="laura@devicesystems.com",  role="support",  is_active=True),
    UserInDB(id=3, name="Pedro Ruiz",     email="pedro@devicesystems.com",  role="user",     is_active=False),
    UserInDB(id=4, name="Diana López",    email="diana@devicesystems.com",  role="user",     is_active=True),
]
_next_id = 5


def _add_headers(response: Response) -> None:
    """Attach custom app headers to every response."""
    response.headers["X-App-Name"] = "device_systems"
    response.headers["X-API-Version"] = "1.0"


# ── GET /users ─────────────────────────────────────────────────────────────────
@router.get(
    "",
    response_model=list[UserResponse],
    summary="List users",
    description="Returns all users. Optionally filter by **role** and/or **is_active**.",
)
def list_users(
    response: Response,
    role: Optional[str] = Query(None, description="Filter by role: admin | support | user"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
):
    _add_headers(response)
    result = _users

    if role is not None:
        allowed = {"admin", "support", "user"}
        if role not in allowed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid role '{role}'. Allowed values: {sorted(allowed)}",
            )
        result = [u for u in result if u.role == role]

    if is_active is not None:
        result = [u for u in result if u.is_active == is_active]

    return result


# ── GET /users/{user_id} ───────────────────────────────────────────────────────
@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get user by ID",
    description="Returns a single user identified by **user_id** (path parameter).",
)
def get_user(user_id: int, response: Response):
    _add_headers(response)
    user = next((u for u in _users if u.id == user_id), None)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id={user_id} not found",
        )
    return user


# ── POST /users ────────────────────────────────────────────────────────────────
@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create user",
    description="Registers a new user. Email must be unique.",
)
def create_user(payload: UserCreate, response: Response):
    global _next_id
    _add_headers(response)

    # Duplicate email check
    if any(u.email == payload.email for u in _users):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A user with email '{payload.email}' already exists",
        )

    new_user = UserInDB(id=_next_id, **payload.model_dump())
    _users.append(new_user)
    _next_id += 1
    return new_user
