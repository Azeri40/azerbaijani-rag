from pathlib import Path

class MdParser:
    def parse(self, file_path: Path) -> str:
        # For now, we treat Markdown as plain text.
        # In the future, this can be enhanced to handle structure.
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()

md_parser = MdParser()
