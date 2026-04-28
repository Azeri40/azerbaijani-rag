from sqlalchemy import Column, Integer, String, ForeignKey, BigInteger, Boolean
from sqlalchemy.orm import relationship
from app.db.base import Base, TimestampMixin


class Document(Base, TimestampMixin):
    __tablename__ = "documents"

    id         = Column(Integer, primary_key=True, index=True)
    user_id    = Column(Integer, ForeignKey("users.id"), nullable=False)
    filename   = Column(String, nullable=False)
    file_type  = Column(String, nullable=False)
    file_size  = Column(BigInteger, nullable=False)
    file_path  = Column(String, nullable=False)
    index_path = Column(String, nullable=True)
    is_indexed = Column(Boolean, default=False)

    user   = relationship("User", back_populates="documents")
    chunks = relationship("Chunk", back_populates="document", cascade="all, delete")
