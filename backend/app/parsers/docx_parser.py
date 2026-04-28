from pathlib import Path
import docx

class DocxParser:
    def parse(self, file_path: Path) -> str:
        doc = docx.Document(file_path)
        full_text = []
        for para in doc.paragraphs:
            full_text.append(para.text)
        return "\n".join(full_text)

docx_parser = DocxParser()
