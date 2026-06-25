def validate_password_strength(v: str) -> str:
    if len(v) < 8:
        raise ValueError("La contraseña debe tener al menos 8 caracteres")
    if not any(c.isupper() for c in v):
        raise ValueError("La contraseña debe contener al menos una letra mayúscula")
    if not any(c.islower() for c in v):
        raise ValueError("La contraseña debe contener al menos una letra minúscula")
    if not any(c.isdigit() for c in v):
        raise ValueError("La contraseña debe contener al menos un número")
    if " " in v:
        raise ValueError("La contraseña no debe contener espacios en blanco")
    return v
