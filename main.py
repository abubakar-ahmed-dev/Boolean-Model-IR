import tkinter as tk
from tkinter import ttk, messagebox

from base_model import BaseModel
from document_loader import DocumentLoader
from text_preprocessor import TextPreprocessor
from index_builder import IndexBuilder
from query_processor import QueryProcessor


class BooleanIRModel(DocumentLoader, TextPreprocessor, IndexBuilder, QueryProcessor, BaseModel):
    pass

class BooleanIRApp:
    def __init__(self, root: tk.Tk, ir_model: BooleanIRModel):
        self.root = root
        self.ir_model = ir_model

        self.root.title("Boolean IR Model")
        self.root.geometry("900x600")
        self.root.minsize(760, 500)
        self.root.configure(bg="#f5f7fb")

        self.setup_styles()
        self.build_ui()

    def setup_styles(self) -> None:
        style = ttk.Style()

        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure(
            "Main.TFrame",
            background="#f5f7fb",
        )

        style.configure(
            "Card.TFrame",
            background="#ffffff",
            relief="flat",
        )

        style.configure(
            "Title.TLabel",
            background="#f5f7fb",
            foreground="#1f2937",
            font=("Segoe UI", 20, "bold"),
        )

        style.configure(
            "Subtitle.TLabel",
            background="#f5f7fb",
            foreground="#6b7280",
            font=("Segoe UI", 10),
        )

        style.configure(
            "CardTitle.TLabel",
            background="#ffffff",
            foreground="#111827",
            font=("Segoe UI", 11, "bold"),
        )

        style.configure(
            "Info.TLabel",
            background="#ffffff",
            foreground="#374151",
            font=("Segoe UI", 10),
        )

        style.configure(
            "Search.TButton",
            font=("Segoe UI", 10, "bold"),
            padding=(14, 10),
        )

        style.configure(
            "Clear.TButton",
            font=("Segoe UI", 10),
            padding=(12, 10),
        )

    def build_ui(self) -> None:
        main_frame = ttk.Frame(self.root, style="Main.TFrame", padding=24)
        main_frame.pack(fill="both", expand=True)

        header_frame = ttk.Frame(main_frame, style="Main.TFrame")
        header_frame.pack(fill="x", pady=(0, 18))

        title_label = ttk.Label(
            header_frame,
            text="Boolean Information Retrieval Model",
            style="Title.TLabel",
        )
        title_label.pack(anchor="w")

        subtitle_label = ttk.Label(
            header_frame,
            text="Search documents using Boolean, phrase, and proximity queries",
            style="Subtitle.TLabel",
        )
        subtitle_label.pack(anchor="w", pady=(4, 0))

        search_card = ttk.Frame(main_frame, style="Card.TFrame", padding=18)
        search_card.pack(fill="x", pady=(0, 16))

        search_title = ttk.Label(
            search_card,
            text="Search Query",
            style="CardTitle.TLabel",
        )
        search_title.pack(anchor="w", pady=(0, 10))

        entry_row = ttk.Frame(search_card, style="Card.TFrame")
        entry_row.pack(fill="x")

        self.query_var = tk.StringVar()

        self.search_entry = ttk.Entry(
            entry_row,
            textvariable=self.query_var,
            font=("Segoe UI", 12),
        )
        self.search_entry.pack(side="left", fill="x", expand=True, ipady=8)
        self.search_entry.bind("<Return>", self.handle_search)

        search_button = ttk.Button(
            entry_row,
            text="Search",
            style="Search.TButton",
            command=self.handle_search,
        )
        search_button.pack(side="left", padx=(10, 0))

        clear_button = ttk.Button(
            entry_row,
            text="Clear",
            style="Clear.TButton",
            command=self.clear_results,
        )
        clear_button.pack(side="left", padx=(10, 0))

        examples_search_queries = ttk.Label(
            search_card,
            text=(
                "Boolean => Trump OR Biden  |   NOT Clinton   |   "
                "Proximity => After years /1   |   Phrase => Hillary Clinton"
            ),
            style="Info.TLabel",
            wraplength=800,
            justify="left",
        )
        examples_search_queries.pack(anchor="w", pady=(12, 0))

        result_card = ttk.Frame(main_frame, style="Card.TFrame", padding=18)
        result_card.pack(fill="both", expand=True)

        result_title = ttk.Label(
            result_card,
            text="Search Result",
            style="CardTitle.TLabel",
        )
        result_title.pack(anchor="w", pady=(0, 12))

        self.detected_type_var = tk.StringVar(value="Detected query type: -")
        detected_type_label = ttk.Label(
            result_card,
            textvariable=self.detected_type_var,
            style="Info.TLabel",
        )
        detected_type_label.pack(anchor="w", pady=(0, 8))

        self.count_var = tk.StringVar(value="Matched documents: 0")
        count_label = ttk.Label(
            result_card,
            textvariable=self.count_var,
            style="Info.TLabel",
        )
        count_label.pack(anchor="w", pady=(0, 12))

        self.result_text = tk.Text(
            result_card,
            font=("Consolas", 12),
            bg="#f9fafb",
            fg="#111827",
            relief="flat",
            wrap="word",
            padx=12,
            pady=12,
            height=16,
        )
        self.result_text.pack(fill="both", expand=True, side="left")
        self.result_text.insert("1.0", "Enter a query and click Search.")
        self.result_text.config(state="disabled")

        scrollbar = ttk.Scrollbar(
            result_card,
            orient="vertical",
            command=self.result_text.yview,
        )
        scrollbar.pack(side="right", fill="y")
        self.result_text.configure(yscrollcommand=scrollbar.set)

        self.search_entry.focus()

    def set_result_text(self, text: str) -> None:
        self.result_text.config(state="normal")
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert("1.0", text)
        self.result_text.config(state="disabled")

    def clear_results(self) -> None:
        self.query_var.set("")
        self.detected_type_var.set("Detected query type: -")
        self.count_var.set("Matched documents: 0")
        self.set_result_text("Enter a query and click Search.")
        self.search_entry.focus()

    def handle_search(self, event=None) -> None:
        query = self.query_var.get().strip()

        if not query:
            messagebox.showwarning("Empty Query", "Please enter a query.")
            return

        try:
            detected_type = self.ir_model.detect_query_type(query)
            result = self.ir_model.evaluate_query(query)

            self.detected_type_var.set(f"Detected query type: {detected_type}")
            self.count_var.set(f"Matched documents: {len(result)}")
            self.set_result_text(self.ir_model.format_doc_ids(result))

        except Exception as error:
            self.detected_type_var.set("Detected query type: error")
            self.count_var.set("Matched documents: 0")
            self.set_result_text(f"Error: {error}")


def main() -> None:
    try:
        ir_model = BooleanIRModel()
        ir_model.load_phase_1_data()
        ir_model.preprocess_documents()
        ir_model.build_phase_3_indexes()

        root = tk.Tk()
        app = BooleanIRApp(root, ir_model)
        root.mainloop()

    except Exception as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()