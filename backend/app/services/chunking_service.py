from typing import List
from app.core.config import settings

class ChunkingService:
    def __init__(self, chunk_size: int = settings.CHUNK_SIZE, chunk_overlap: int = settings.CHUNK_OVERLAP):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def split_text(self, text: str) -> List[str]:
        """
        Splits text into chunks of a fixed size with some overlap.
        Uses a simple character-based split for now.
        """
        if not text:
            return []

        chunks = []
        start = 0
        text_len = len(text)

        while start < text_len:
            # Define the end of the chunk
            end = start + self.chunk_size

            # If not at the end of the text, try to find a newline or space to split cleanly
            if end < text_len:
                # Look for the last newline in the overlap zone or at the end of chunk
                last_newline = text.rfind('\n', start, end)
                if last_newline != -1 and last_newline > start:
                    end = last_newline + 1
                else:
                    # Fallback: look for the last space
                    last_space = text.rfind(' ', start, end)
                    if last_space != -1 and last_space > start:
                        end = last_space + 1

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            # Move the start pointer back by the overlap
            start = end - self.chunk_overlap

            # Ensure we are actually moving forward to avoid infinite loops
            if start < 0 or start >= end:
                start = end

        return chunks

chunking_service = ChunkingService()
