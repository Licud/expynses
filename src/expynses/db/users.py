from ._engine import get_session
from ._models import User

from sqlalchemy import select


def get_password_hash() -> str | None:
    with get_session() as session:
        return session.scalars(select(User.password_hash)).first()
