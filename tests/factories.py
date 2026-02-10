"""
Simple factory helpers for creating test data.

Usage in tests:
    from tests.factories import make_activity, make_user

    activity = make_activity(name="My Activity")
    user = make_user(email="test@example.com")
"""

import uuid
from datetime import datetime, timezone

from app.core.security import hash_password
from app.domains.activities.models import Activity
from app.domains.auth.models import User, UserRole


def make_activity(**overrides) -> Activity:
    defaults = {
        "id": uuid.uuid4(),
        "name": "Test Activity",
    }
    defaults.update(overrides)
    return Activity(**defaults)


def make_user(**overrides) -> User:
    defaults = {
        "id": uuid.uuid4(),
        "email": f"user-{uuid.uuid4().hex[:8]}@test.com",
        "hashed_password": hash_password("password123"),
        "full_name": "Test User",
        "role": UserRole.USER.value,
        "is_active": True,
    }
    defaults.update(overrides)
    return User(**defaults)
