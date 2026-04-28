from pathlib import Path
from typing import Protocol, Dict

from app.parsers.pdf_parser import pdf_parser
from app.parsers.docx_parser import docx_parser
from app.parsers.txt_parser import txt_parser
from app.parsers.md_parser import md_parser

class DocumentParser(Protocol):
    def parse(self, file_path: Path) -> str:
        ...

class ParserService:
    def __init__(self):
        self._parsers: Dict[str, any] = {
            ".pdf": pdf_parser,
            ".docx": docx_parser,
            ".txt": txt_parser,
            ".md": md_parser
        }

    def parse_file(self, file_path: str) -> str:
        path = Path(file_path)
        extension = path.suffix.lower()

        parser = self._parsers.get(extension)
        if not parser:
            raise ValueError(f"Unsupported file extension: {extension}")

        return parser.parse(path)

parser_service = ParserService()
