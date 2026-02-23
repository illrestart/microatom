import uuid
from sqlalchemy import Column, BigInteger, String, Enum, DateTime, Boolean, Integer, JSON
from app.models.base import Base, TimestampMixin, SoftDeleteMixin


class Admin(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "admins"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    uuid = Column(String(36), unique=True, nullable=False, default=lambda: str(uuid.uuid4()))
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(
        Enum("super_admin", "admin", "moderator", name="admin_role"),
        default="admin",
        nullable=False,
    )
    status = Column(
        Enum("active", "inactive", "banned", name="admin_status"),
        default="active",
        nullable=False,
    )

    # 2FA fields
    totp_secret = Column(String(32), nullable=True)
    totp_enabled = Column(Boolean, default=False, nullable=False)
    totp_verified_at = Column(DateTime, nullable=True)
    backup_codes = Column(JSON, nullable=True)

    # Login info
    last_login_at = Column(DateTime, nullable=True)
    last_login_ip = Column(String(45), nullable=True)
    login_attempts = Column(Integer, default=0, nullable=False)
    locked_until = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<Admin(id={self.id}, username={self.username})>"
