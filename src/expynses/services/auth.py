import hashlib
import hmac

import expynses.db.users as db_users


def check_password(password: str) -> bool:
    stored = db_users.get_password_hash()
    if stored is None:
        return False

    _, n, r, p, salt, expected = stored.split("$")
    actual = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=int(n), r=int(r), p=int(p))
    return hmac.compare_digest(actual, bytes.fromhex(expected))
