from pathlib import Path

class TxtParser:
    def parse(self, file_path: Path) -> str:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()

txt_parser = TxtParser()
