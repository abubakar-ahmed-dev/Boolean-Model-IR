from typing import Dict, Set, Tuple


class DocumentLoader:
    # loading all speech files and store each one as a separate document.
    def load_documents(self) -> Dict[int, str]:
        if not self.speeches_path.exists() or not self.speeches_path.is_dir():
            raise FileNotFoundError(f"Speeches folder not found: {self.speeches_path}")

        loaded_docs: Dict[int, str] = {}

        for file_path in self.speeches_path.iterdir():
            if not file_path.is_file():
                continue

            file_name = file_path.stem if file_path.suffix else file_path.name

            if not file_name.startswith("speech_"):
                continue

            doc_id_part = file_name.replace("speech_", "", 1)
            if not doc_id_part.isdigit():
                continue

            doc_id = int(doc_id_part)

            with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
                loaded_docs[doc_id] = file.read()

        if not loaded_docs:
            raise ValueError("No valid speech files were found in the speeches folder.")

        self.documents = dict(sorted(loaded_docs.items()))
        return self.documents

    # loading all stopwords from the file into a set.
    def load_stopwords(self) -> Set[str]:
        if not self.stopwords_path.exists() or not self.stopwords_path.is_file():
            raise FileNotFoundError(f"Stopword file not found: {self.stopwords_path}")

        stopword_set: Set[str] = set()

        with open(self.stopwords_path, "r", encoding="utf-8", errors="ignore") as file:
            for line in file:
                word = line.strip().lower()
                if word:
                    stopword_set.add(word)

        if not stopword_set:
            raise ValueError("Stopword file is empty or could not be read properly.")

        self.stopwords = stopword_set
        return self.stopwords

    def load_phase_1_data(self) -> Tuple[Dict[int, str], Set[str]]:
        docs = self.load_documents()
        stopwords = self.load_stopwords()
        return docs, stopwords