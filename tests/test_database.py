"""Tests for database models and CRUD operations."""

import pytest
from database.models import User, get_db, Base, engine
from database.crud import get_user_by_username, get_user_by_email, create_user, hash_password, verify_password


@pytest.fixture(scope="function")
def setup_database():
    """Set up clean database for each test."""
    # Create tables
    Base.metadata.create_all(bind=engine)
    yield
    # Drop tables after test
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def session(setup_database):
    """Get a database session for each test."""
    from database.models import get_db
    db = next(get_db())
    yield db
    db.close()


class TestDatabaseModels:
    """Test SQLAlchemy models."""

    def test_user_model_has_required_fields(self):
        """User model should have id, username, email, password fields."""
        assert hasattr(User, 'id')
        assert hasattr(User, 'username')
        assert hasattr(User, 'email')
        assert hasattr(User, 'hashed_password')
        assert hasattr(User, 'is_active')
        assert hasattr(User, 'created_at')


class TestCRUDOperations:
    """Test database CRUD operations."""

    def test_get_user_by_username_not_exists(self, session):
        """Getting non-existent user should return None."""
        result = get_user_by_username(session, "nonexistent_user")
        assert result is None

    def test_get_user_by_username_exists(self, session):
        """Getting existing user should return user object."""
        # Create user first
        hashed = hash_password("testpass123")
        user = create_user(session, "testuser", "test@example.com", hashed)
        # Now retrieve
        result = get_user_by_username(session, "testuser")
        assert result is not None
        assert result.username == "testuser"
        assert result.email == "test@example.com"

    def test_get_user_by_email(self, session):
        """Getting user by email should work."""
        hashed = hash_password("testpass123")
        user = create_user(session, "testuser2", "test2@example.com", hashed)
        result = get_user_by_email(session, "test2@example.com")
        assert result is not None
        assert result.username == "testuser2"

    def test_create_user_unique_constraints(self, session):
        """Creating user with duplicate username should fail."""
        hashed = hash_password("testpass123")
        create_user(session, "uniqueuser", "unique@example.com", hashed)
        
        # Try to create another user with same username
        from sqlalchemy.exc import IntegrityError
        try:
            create_user(session, "uniqueuser", "another@example.com", hash_password("pass123"))
            assert False, "Should have raised IntegrityError"
        except IntegrityError:
            pass  # Expected


class TestPasswordHandling:
    """Test password hashing and verification."""

    def test_hash_password_generates_string(self, session):
        """Hashing password should produce a string."""
        hashed = hash_password("mypassword")
        assert isinstance(hashed, str)
        assert len(hashed) == 64  # SHA-256 hex digest length

    def test_verify_password_correct(self, session):
        """Verifying correct password should return True."""
        hashed = hash_password("correct_password")
        result = verify_password("correct_password", hashed)
        assert result is True

    def test_verify_password_incorrect(self, session):
        """Verifying wrong password should return False."""
        hashed = hash_password("correct_password")
        result = verify_password("wrong_password", hashed)
        assert result is False

    def test_verify_password_empty(self, session):
        """Verifying empty password should return False."""
        result = verify_password("", "somehash")
        assert result is False