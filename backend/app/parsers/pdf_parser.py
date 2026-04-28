from pathlib import Path
import PyPDF2

class PdfParser:
    def parse(self, file_path: Path) -> str:
        text = ""
        with open(file_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                extracted_text = page.extract_text()
                if extracted_text:
                    text += extracted_text + "\n"
        return text

pdf_parser = PdfParser()
