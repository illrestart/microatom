from sqlalchemy import Column, BigInteger, String, Enum, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin


class OAuthAccount(Base, TimestampMixin):
    __tablename__ = "oauth_accounts"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    provider = Column(
        Enum("google", "facebook", "apple", "github", name="oauth_provider"),
        nullable=False,
    )
    provider_user_id = Column(String(255), nullable=False)
    access_token = Column(Text, nullable=True)
    refresh_token = Column(Text, nullable=True)
    token_expires_at = Column(DateTime, nullable=True)
    raw_data = Column(JSON, nullable=True)

    # Relationships
    user = relationship("User", back_populates="oauth_accounts")

    __table_args__ = (
        {"mysql_engine": "InnoDB"},
    )

    def __repr__(self):
        return f"<OAuthAccount(id={self.id}, provider={self.provider})>"
