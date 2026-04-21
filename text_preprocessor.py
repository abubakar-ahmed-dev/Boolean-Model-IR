import re
from typing import Dict, List, Tuple
from nltk.stem import PorterStemmer


class TextPreprocessor:
    porter = PorterStemmer()

    # Using Porter stemmer for stemming.
    def simple_stem(self, word: str) -> str:
        return self.porter.stem(word)
    
     # Converting text into tokens:
    
    def preprocess_text(self, text: str, remove_stopwords: bool = True) -> List[str]:
        text = text.lower()

        # Below Regex keep numbers, decimals, comma-separated numbers (like 33,000), words, and underscored words together.
        raw_tokens = re.findall(r"\d+(?:[.,]\d+)*|[a-z]+(?:_[a-z]+)*", text)

        processed_tokens: List[str] = []

        for token in raw_tokens:
            # converting numbers like 33,000 into 33000
            if any(char.isdigit() for char in token):
                token = token.replace(",", "")

            if remove_stopwords and token in self.stopwords:
                continue

            # I kept numeric tokens unchanged without stemming.
            if re.fullmatch(r"\d+(?:\.\d+)?", token):
                processed_tokens.append(token)
                continue

            stemmed_token = self.simple_stem(token)

            if remove_stopwords and stemmed_token in self.stopwords:
                continue

            if stemmed_token:
                processed_tokens.append(stemmed_token)

        return processed_tokens

    # Making Posting Lists:
    def preprocess_documents(self) -> Dict[int, List[str]]:
        if not self.documents:
            raise ValueError("Documents are not loaded.")

        if not self.stopwords:
            raise ValueError("Stopwords are not loaded.")

        processed_docs: Dict[int, List[str]] = {}
        position_docs: Dict[int, List[str]] = {}
        positions_by_doc: Dict[int, List[Tuple[str, int]]] = {}

        for doc_id, text in self.documents.items():
            boolean_tokens = self.preprocess_text(text, remove_stopwords=True)
            positional_tokens = self.preprocess_text(text, remove_stopwords=False)

            processed_docs[doc_id] = boolean_tokens
            position_docs[doc_id] = positional_tokens
            positions_by_doc[doc_id] = [
                (token, position) for position, token in enumerate(positional_tokens)
            ]

        self.processed_documents = processed_docs
        self.position_processed_documents = position_docs
        self.document_positions = positions_by_doc

        return self.processed_documents