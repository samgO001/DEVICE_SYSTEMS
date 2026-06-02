"""Simulación de base de datos en memoria para usuarios."""

from app.schemas.user_schema import UserInDB

_users: list[UserInDB] = [
    UserInDB(
        id=1,
        name="Carlos Mendoza",
        email="carlos@devicesystems.com",
        role="admin",
        is_active=True,
    ),
    UserInDB(
        id=2,
        name="Laura Gómez",
        email="laura@devicesystems.com",
        role="support",
        is_active=True,
    ),
    UserInDB(
        id=3,
        name="Pedro Ruiz",
        email="pedro@devicesystems.com",
        role="user",
        is_active=False,
    ),
    UserInDB(
        id=4,
        name="Diana López",
        email="diana@devicesystems.com",
        role="user",
        is_active=True,
    ),
]

_next_id: int = 5

ALLOWED_ROLES = frozenset({"admin", "support", "user"})


def get_all_users() -> list[UserInDB]:
    return _users


def get_user_by_id(user_id: int) -> UserInDB | None:
    return next((u for u in _users if u.id == user_id), None)


def email_exists(email: str, exclude_user_id: int | None = None) -> bool:
    return any(
        u.email == email and (exclude_user_id is None or u.id != exclude_user_id)
        for u in _users
    )


def add_user(user: UserInDB) -> UserInDB:
    global _next_id
    _users.append(user)
    _next_id += 1
    return user


def get_next_id() -> int:
    return _next_id


def update_user_in_db(user_id: int, updated: UserInDB) -> UserInDB | None:
    for index, user in enumerate(_users):
        if user.id == user_id:
            _users[index] = updated
            return updated
    return None


def delete_user_from_db(user_id: int) -> bool:
    for index, user in enumerate(_users):
        if user.id == user_id:
            _users.pop(index)
            return True
    return False
