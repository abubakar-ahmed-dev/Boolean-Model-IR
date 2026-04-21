import re
from typing import List, Optional, Set, Tuple

class QueryProcessor:
    # I return the set of all document ids.
    def get_all_doc_ids(self) -> Set[int]:
        return set(self.documents.keys())

    # Preprocessing Boolean Query:
    
    def preprocess_boolean_query_term(self, term: str) -> Optional[str]:
        tokens = self.preprocess_text(term, remove_stopwords=True)
        if not tokens:
            return None
        return tokens[0]

    # I preprocess one query term for positional matching.
    def preprocess_positional_query_term(self, term: str) -> Optional[str]:
        tokens = self.preprocess_text(term, remove_stopwords=False)
        if not tokens:
            return None
        return tokens[0]

    # Getting Posing list of boolean Query
    def get_posting_list(self, term: str) -> Set[int]:
        normalized_term = self.preprocess_boolean_query_term(term)
        if normalized_term is None:
            return set()
        return set(self.inverted_index.get(normalized_term, set()))

    # applying the Boolean operation on two document sets.
    def apply_boolean_operator(
        self, left_docs: Set[int], operator: str, right_docs: Set[int]
    ) -> Set[int]:
        operator = operator.upper()

        if operator == "AND":
            return left_docs & right_docs
        if operator == "OR":
            return left_docs | right_docs

        raise ValueError(f"Unsupported operator: {operator}")

    # Just Formatting for Output
    def format_doc_ids(self, doc_ids: Set[int]) -> str:
        if not doc_ids:
            return "{}"
        return "{" + ", ".join(str(doc_id) for doc_id in sorted(doc_ids)) + "}"

    # I Tokenezing Boolean query:
    
    def tokenize_boolean_query(self, query: str) -> List[str]:
    
        token_pattern = (
            r"\(|\)|\bAND\b|\bOR\b|\bNOT\b|"
            r"\d+(?:[.,]\d+)*|[A-Za-z]+(?:_[A-Za-z]+)*"
        )

        tokens = re.findall(token_pattern, query, flags=re.IGNORECASE)

        if not tokens:
            raise ValueError("Could not parse the Boolean query.")

        return tokens

    # Parsing single Boolean factor like NOT term, bracketed query, or single term.
    def _parse_boolean_factor(
        self, tokens: List[str], index: int
    ) -> Tuple[Set[int], int]:
        if index >= len(tokens):
            raise ValueError("Incomplete Boolean query.")

        token = tokens[index]
        upper_token = token.upper()

        if upper_token == "NOT":
            result_docs, next_index = self._parse_boolean_factor(tokens, index + 1)
            return self.get_all_doc_ids() - result_docs, next_index

        if token == "(":
            result_docs, next_index = self._parse_boolean_expression(tokens, index + 1)

            if next_index >= len(tokens) or tokens[next_index] != ")":
                raise ValueError("Missing closing parenthesis in query.")

            return result_docs, next_index + 1

        if upper_token in {"AND", "OR", ")"}:
            raise ValueError(f"Unexpected token in query: {token}")

        return self.get_posting_list(token), index + 1

    def _parse_boolean_expression(
        self, tokens: List[str], index: int
    ) -> Tuple[Set[int], int]:
        result_docs, index = self._parse_boolean_factor(tokens, index)

        while index < len(tokens) and tokens[index].upper() in {"AND", "OR"}:
            operator = tokens[index].upper()
            right_docs, index = self._parse_boolean_factor(tokens, index + 1)
            result_docs = self.apply_boolean_operator(result_docs, operator, right_docs)

        return result_docs, index


    def evaluate_boolean_query(self, query: str) -> Set[int]:
        if not self.inverted_index:
            raise ValueError("Inverted index is not built yet. Run Phase 3 first.")

        query = query.strip()
        if not query:
            raise ValueError("Query cannot be empty.")

        if "/" in query:
            raise ValueError("Use proximity mode for /k queries.")

        tokens = self.tokenize_boolean_query(query)
        result_docs, next_index = self._parse_boolean_expression(tokens, 0)

        if next_index != len(tokens):
            raise ValueError("Invalid or incomplete Boolean query.")

        return result_docs

    # Intersecting posting lists of two terms
    def _positions_match(
        self,
        positions1: List[int],
        positions2: List[int],
        k: int,
        ordered: bool = False,
    ) -> bool:
        required_distance = k + 1

        if ordered:
            for p1 in positions1:
                for p2 in positions2:
                    if p2 - p1 == required_distance:
                        return True
            return False

        for p1 in positions1:
            for p2 in positions2:
                if abs(p1 - p2) == required_distance:
                    return True
        return False

    # evaluateing proximity query using the positional index
    def evaluate_proximity_query(
        self, term1: str, term2: str, k: int, ordered: bool = False
    ) -> Set[int]:
        if not self.positional_index:
            raise ValueError("Positional index is not built")

        if k < 0:
            raise ValueError("k cannot be negative.")

        normalized_term1 = self.preprocess_positional_query_term(term1)
        normalized_term2 = self.preprocess_positional_query_term(term2)

        if normalized_term1 is None or normalized_term2 is None:
            return set()

        postings1 = self.positional_index.get(normalized_term1, {})
        postings2 = self.positional_index.get(normalized_term2, {})

        common_docs = set(postings1.keys()) & set(postings2.keys())
        matched_docs: Set[int] = set()

        for doc_id in common_docs:
            positions1 = postings1[doc_id]
            positions2 = postings2[doc_id]

            if self._positions_match(positions1, positions2, k, ordered=ordered):
                matched_docs.add(doc_id)

        return matched_docs

    
    def evaluate_explicit_proximity_query(self, query: str) -> Set[int]:
        match = re.fullmatch(r"\s*(\S+)\s+(\S+)\s*/\s*(\d+)\s*", query)
        if not match:
            raise ValueError("Invalid proximity query format. Use: term1 term2 /k")

        term1, term2, k_text = match.groups()
        k = int(k_text)

        return self.evaluate_proximity_query(term1, term2, k, ordered=False)

    # Evaluating a 2-word phrase query
    def evaluate_phrase_query(self, query: str) -> Set[int]:
        parts = query.strip().split()

        if len(parts) != 2:
            raise ValueError("Phrase query must contain exactly 2 terms.")

        term1, term2 = parts
        return self.evaluate_proximity_query(term1, term2, 0, ordered=True)

    
    def detect_query_type(self, query: str) -> str:
        query = query.strip()
        if not query:
            raise ValueError("Query cannot be empty.")

        if re.fullmatch(r"\s*\S+\s+\S+\s*/\s*\d+\s*", query):
            return "explicit_proximity"

        if re.search(r"\b(AND|OR|NOT)\b", query, flags=re.IGNORECASE):
            return "boolean"

        if "(" in query or ")" in query:
            return "boolean"

        parts = query.split()

        if len(parts) == 2:
            return "phrase"

        if len(parts) == 1:
            return "boolean"

        raise ValueError(
            "Unsupported query format. Use a Boolean query, a 2-word phrase, or a proximity query like term1 term2 /k."
        )

    def evaluate_query(self, query: str) -> Set[int]:
        query_type = self.detect_query_type(query)

        if query_type == "explicit_proximity":
            return self.evaluate_explicit_proximity_query(query)

        if query_type == "phrase":
            return self.evaluate_phrase_query(query)

        if query_type == "boolean":
            return self.evaluate_boolean_query(query)

        raise ValueError("Unknown query type.")
