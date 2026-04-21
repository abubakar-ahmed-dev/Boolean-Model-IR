from typing import Dict, List, Set, Tuple


class IndexBuilder:
    # Building inverted index:
    
    def build_inverted_index(self) -> Dict[str, Set[int]]:
        if not self.processed_documents:
            raise ValueError("Processed documents not found. Run Phase 2 first.")

        inverted: Dict[str, Set[int]] = {}

        for doc_id, tokens in self.processed_documents.items():
            for token in set(tokens):
                if token not in inverted:
                    inverted[token] = set()
                inverted[token].add(doc_id)

        self.inverted_index = dict(sorted(inverted.items()))
        return self.inverted_index



    # Maling positional index for phrase and proximity queries:
    
    def build_positional_index(self) -> Dict[str, Dict[int, List[int]]]:
        if not self.position_processed_documents:
            raise ValueError("Positional token documents not found.")

        positional: Dict[str, Dict[int, List[int]]] = {}

        for doc_id, tokens in self.position_processed_documents.items():
            for position, token in enumerate(tokens):
                if token not in positional:
                    positional[token] = {}
                if doc_id not in positional[token]:
                    positional[token][doc_id] = []
                positional[token][doc_id].append(position)

        self.positional_index = dict(sorted(positional.items()))
        return self.positional_index

    
    def build_phase_3_indexes(
        self,
    ) -> Tuple[Dict[str, Set[int]], Dict[str, Dict[int, List[int]]]]:
        inverted = self.build_inverted_index()
        positional = self.build_positional_index()
        return inverted, positional