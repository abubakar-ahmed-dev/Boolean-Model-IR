from pathlib import Path
from typing import Dict, List, Set, Tuple


class BaseModel:
    def __init__(self, base_path: str = "."):
        self.base_path = Path(base_path)
        self.speeches_path = self.base_path / "speeches"
        self.stopwords_path = self.base_path / "Stopword-List.txt"

        self.documents: Dict[int, str] = {}
        self.stopwords: Set[str] = set()

        self.processed_documents: Dict[int, List[str]] = {}
        self.position_processed_documents: Dict[int, List[str]] = {}
        self.document_positions: Dict[int, List[Tuple[str, int]]] = {}

        # Phase 3 storage
        self.inverted_index: Dict[str, Set[int]] = {}
        self.positional_index: Dict[str, Dict[int, List[int]]] = {}