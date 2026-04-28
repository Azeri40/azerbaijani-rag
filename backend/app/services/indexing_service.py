import faiss
import numpy as np
from sqlalchemy.orm import Session
from pathlib import Path

from app.core.config import settings
from app.models.document import Document
from app.models.chunk import Chunk
from app.services.parser_service import parser_service
from app.services.chunking_service import chunking_service
from app.services.embedding_service import embedding_service

class IndexingService:
    def __init__(self, index_dir: Path = settings.FAISS_INDEX_DIR):
        self.index_dir = index_dir
        self.index_dir.mkdir(parents=True, exist_ok=True)

    def index_document(self, db: Session, document_id: int):
        """
        Complete pipeline: Parse -> Chunk -> Embed -> Index
        """
        document = db.query(Document).filter(Document.id == document_id).first()
        if not document:
            return

        try:
            # 1. Parse
            text = parser_service.parse_file(document.file_path)

            # 2. Chunk
            text_chunks = chunking_service.split_text(text)

            # 3. Save chunks to DB
            db_chunks = []
            for i, content in enumerate(text_chunks):
                db_chunk = Chunk(
                    document_id=document.id,
                    content=content,
                    chunk_index=i
                )
                db.add(db_chunk)
                db_chunks.append(db_chunk)
            db.commit()

            # 4. Generate embeddings
            embeddings = embedding_service.embed_documents(text_chunks)
            embeddings_np = np.array(embeddings).astype('float32')

            # 5. Create FAISS index
            dimension = embeddings_np.shape[1]
            index = faiss.IndexFlatL2(dimension)
            index.add(embeddings_np)

            # 6. Save FAISS index to disk
            index_path = self.index_dir / f"doc_{document.id}.index"
            faiss.write_index(index, str(index_path))

            # 7. Update document status
            document.is_indexed = True
            document.index_path = str(index_path)
            db.commit()

        except Exception as e:
            db.rollback()
            # In a real app, you'd log this properly
            print(f"Error indexing document {document_id}: {str(e)}")
            raise e

indexing_service = IndexingService()
