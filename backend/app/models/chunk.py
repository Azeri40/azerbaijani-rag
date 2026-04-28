from sqlalchemy import Column, Integer, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.db.base import Base, TimestampMixin

class Chunk(Base, TimestampMixin):
    __tablename__ = "chunks"

    id       = Column(Integer, primary_key=True, index = True)
    document_id  = Column(Integer, ForeignKey("documents.id"), nullable = False)
    content    =  Column(Text, nullable = False)
    chunk_index = Column(Integer, nullable= False)

    document = relationship("Document", back_populates= "chunks")