from slowapi import Limiter
from slowapi.util import get_remote_address

# Limit requests by client remote IP address
limiter = Limiter(key_func=get_remote_address)
