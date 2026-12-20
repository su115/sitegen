import hashlib
import hmac
from pathlib import Path


class SafePath(Path):
    def write_text_if_changed(self, text: str, encoding: str = "utf-8", algorithm: str = "md5") -> bool:
        new_hash = hashlib.new(algorithm, text.encode(encoding)).hexdigest().lower()
        if self.is_file():
            old_text = self.read_text(encoding=encoding)
            old_hash = hashlib.new(algorithm, old_text.encode(encoding)).hexdigest().lower()
            if hmac.compare_digest(old_hash, new_hash):
                return False
        self.parent.mkdir(parents=True, exist_ok=True)
        self.write_text(text, encoding=encoding)
        return True
