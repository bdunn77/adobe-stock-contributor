from __future__ import annotations

import queue
import threading
import traceback
import webbrowser
from pathlib import Path
from tkinter import BOTH, END, LEFT, RIGHT, VERTICAL, W, X, Y, BooleanVar, IntVar, StringVar, Tk, messagebox
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText

import workflow
from engine import concepts as concept_bank

APP_TITLE = "Adobe Stock Contributor"
CATEGORY_LABELS = [f"{number} - {name}" for number, name in sorted(concept_bank.CATEGORIES.items())]


class App:
    def __init__(self, root: Tk) -> None:
        self.root = root
        self.config = workflow.load_config()
        self.overrides = workflow.load_overrides()
        self.provider_var = StringVar(value=workflow.active_provider(self.config))
        self.selected_concept: str | None = None
        self.eligible_rows: list[dict] = []
        self.log_queue: queue.Queue[str] = queue.Queue()
        self.worker: threading.Thread | None = None
        self.stop_event = threading.Event()
        self.current_model = StringVar(
            value=workflow.provider_settings(self.config).get("model")
            or workflow.KNOWN_ELIGIBLE_MODELS[0]
        )
        self.api_key_label = StringVar(value=self._api_key_label_text())
        self.api_key = StringVar(value="")
        self.output_dir = StringVar(value=str(workflow.default_output_dir()))
        self.batch_var = StringVar(value="")
        self.batch_info = StringVar(value="")
        self.per_concept = IntVar(value=1)
        self.dry_run_only = BooleanVar(value=True)
        self.status = StringVar(value="Ready")

        root.title(APP_TITLE)
        root.geometry("1180x780")
        root.minsize(980, 640)
        self._build_layout()
        self._load_concepts()
        self.root.after(150, self._drain_log)
        self.root.after(300, self.refresh_models)
        self.root.after(400, self.refresh_batches)
        self.log("Welcome. Dry run creates no images and spends no credits.")

    # ---------------------------------------------------------------- layout
    def _build_layout(self) -> None:
        outer = ttk.Frame(self.root, padding=10)
        outer.pack(fill=BOTH, expand=True)

        self._build_header(outer)

        notebook = ttk.Notebook(outer)
        notebook.pack(fill=BOTH, expand=True, pady=(8, 6))

        build_tab = ttk.Frame(notebook, padding=8)
        concepts_tab = ttk.Frame(notebook, padding=8)
        output_tab = ttk.Frame(notebook, padding=8)
        notebook.add(build_tab, text="Build")
        notebook.add(concepts_tab, text="Concepts")
        notebook.add(output_tab, text="Results and CSV")

        self._build_build_tab(build_tab)
        self._build_concepts_tab(concepts_tab)
        self._build_output_tab(output_tab)

    def _build_header(self, parent: ttk.Frame) -> None:
        header = ttk.Frame(parent)
        header.pack(fill=X)
        ttk.Label(header, text=APP_TITLE, font=("Segoe UI", 15, "bold")).pack(side=LEFT)
        ttk.Label(header, textvariable=self.status, foreground="#555").pack(side=RIGHT)

        row = ttk.Frame(parent)
        row.pack(fill=X, pady=(6, 0))
        ttk.Label(row, text="Provider:").pack(side=LEFT)
        self.provider_box = ttk.Combobox(
            row, textvariable=self.provider_var,
            values=workflow.provider_ids(self.config), width=10, state="readonly",
        )
        self.provider_box.pack(side=LEFT, padx=(6, 10))
        self.provider_box.bind("<<ComboboxSelected>>", self.on_provider_change)
        names = ", ".join(
            workflow.provider_label(self.config, pid) for pid in workflow.provider_ids(self.config)
        )
        ttk.Label(row, text=f"Switch between {names} at any time.").pack(side=LEFT)

        row2 = ttk.Frame(parent)
        row2.pack(fill=X, pady=(4, 0))
        ttk.Label(row2, textvariable=self.api_key_label).pack(side=LEFT)
        entry = ttk.Entry(row2, textvariable=self.api_key, width=48, show="*")
        entry.pack(side=LEFT, padx=(6, 10))
        ttk.Label(row2, text="Kept in memory for this session only, never written to disk.").pack(side=LEFT)

    def _build_build_tab(self, parent: ttk.Frame) -> None:
        model_row = ttk.Frame(parent)
        model_row.pack(fill=X)
        ttk.Label(model_row, text="Adobe-eligible model:").pack(side=LEFT)
        self.model_box = ttk.Combobox(model_row, textvariable=self.current_model, width=34, state="readonly")
        self.model_box.pack(side=LEFT, padx=(6, 10))
        ttk.Button(model_row, text="Refresh models", command=self.refresh_models).pack(side=LEFT)
        ttk.Label(model_row, text="   Images per concept:").pack(side=LEFT)
        # Matches compliance.max_variants_per_run; type a value or use the
        # arrows. Distinct variations are separate images, not similar variants.
        ttk.Spinbox(model_row, from_=1, to=500, width=5,
                    textvariable=self.per_concept).pack(side=LEFT, padx=(6, 0))

        self.model_note = ttk.Label(parent, text="Only models that natively reach Adobe's 4 MP minimum are listed.", foreground="#555")
        self.model_note.pack(anchor=W, pady=(4, 8))

        buttons = ttk.Frame(parent)
        buttons.pack(fill=X, pady=(0, 8))
        ttk.Button(buttons, text="1. Dry run (no credits)", command=self.run_dry_run).pack(side=LEFT)
        ttk.Button(buttons, text="2. Generate images", command=self.run_generate).pack(side=LEFT, padx=8)
        ttk.Button(buttons, text="Stop", command=self.stop_work).pack(side=LEFT)
        ttk.Button(buttons, text="Open output folder", command=self.open_output).pack(side=LEFT, padx=8)

        self.progress = ttk.Progressbar(parent, mode="indeterminate")
        self.progress.pack(fill=X, pady=(0, 8))

        ttk.Label(parent, text="Activity log").pack(anchor=W)
        self.log_box = ScrolledText(parent, height=22, wrap="word", font=("Consolas", 9))
        self.log_box.pack(fill=BOTH, expand=True)
        self.log_box.configure(state="disabled")

    def _build_concepts_tab(self, parent: ttk.Frame) -> None:
        left = ttk.Frame(parent)
        left.pack(side=LEFT, fill=Y)
        ttk.Label(left, text="Concept bank (click In to include)").pack(anchor=W)
        self.concept_tree = ttk.Treeview(
            left,
            columns=("use", "cat", "type"),
            show="tree headings",
            height=24,
            selectmode="browse",
        )
        self.concept_tree.heading("#0", text="Concept")
        self.concept_tree.heading("use", text="In")
        self.concept_tree.heading("cat", text="Cat")
        self.concept_tree.heading("type", text="Type")
        self.concept_tree.column("#0", width=280, anchor="w")
        self.concept_tree.column("use", width=40, anchor="center")
        self.concept_tree.column("cat", width=50, anchor="center")
        self.concept_tree.column("type", width=90, anchor="center")
        self.concept_tree.pack(fill=Y, expand=True)
        self.concept_tree.bind("<Button-1>", self._toggle_concept)
        self.concept_tree.bind("<<TreeviewSelect>>", self._on_concept_select)

        actions = ttk.Frame(left)
        actions.pack(fill=X, pady=6)
        ttk.Button(actions, text="Select all", command=lambda: self._set_all(True)).pack(side=LEFT)
        ttk.Button(actions, text="Clear", command=lambda: self._set_all(False)).pack(side=LEFT, padx=6)

        grow = ttk.Frame(left)
        grow.pack(fill=X, pady=(0, 6))
        ttk.Button(grow, text="Grow variations with AI", command=self.run_grow).pack(side=LEFT)
        self.pool_note = ttk.Label(left, text="", foreground="#555",
                                   wraplength=300, justify=LEFT)
        self.pool_note.pack(anchor=W)

        right = ttk.Frame(parent, padding=(12, 0, 0, 0))
        right.pack(side=LEFT, fill=BOTH, expand=True)

        self.editor_fields: dict[str, object] = {}
        self._add_editor_field(right, "niche", "Niche label")
        self._add_editor_field(right, "title", "Adobe title (max 70 characters)")
        self._add_editor_field(right, "category", "Category", kind="category")
        self._add_editor_field(right, "content_type", "Content type", kind="content")
        self._add_editor_field(right, "aspect", "Aspect ratio")

        ttk.Label(right, text="Keywords (comma separated, 5-49, most important first)").pack(anchor=W, pady=(8, 2))
        self.keywords_box = ScrolledText(right, height=7, wrap="word", font=("Consolas", 9))
        self.keywords_box.pack(fill=X)

        ttk.Label(right, text="Prompts (one per line, generic and trademark-free)").pack(anchor=W, pady=(8, 2))
        self.prompts_box = ScrolledText(right, height=8, wrap="word", font=("Consolas", 9))
        self.prompts_box.pack(fill=BOTH, expand=True)

        editor_actions = ttk.Frame(right)
        editor_actions.pack(fill=X, pady=8)
        ttk.Button(editor_actions, text="Save changes", command=self.save_concept).pack(side=LEFT)
        ttk.Button(editor_actions, text="Reset to research default", command=self.reset_concept).pack(side=LEFT, padx=8)
        self.editor_note = ttk.Label(right, text="Select a concept to edit.", foreground="#555")
        self.editor_note.pack(anchor=W)

        self._refresh_pool_note()

    def _add_editor_field(self, parent: ttk.Frame, key: str, label: str, kind: str = "text") -> None:
        row = ttk.Frame(parent)
        row.pack(fill=X, pady=2)
        ttk.Label(row, text=label, width=34).pack(side=LEFT)
        if kind == "category":
            widget = ttk.Combobox(row, values=CATEGORY_LABELS, state="readonly")
        elif kind == "content":
            widget = ttk.Combobox(row, values=["photo", "illustration"], state="readonly")
        else:
            widget = ttk.Entry(row)
        widget.pack(side=LEFT, fill=X, expand=True)
        self.editor_fields[key] = widget

    def _build_output_tab(self, parent: ttk.Frame) -> None:
        row = ttk.Frame(parent)
        row.pack(fill=X)
        ttk.Label(row, text="Base folder:").pack(side=LEFT)
        ttk.Entry(row, textvariable=self.output_dir).pack(side=LEFT, fill=X, expand=True, padx=6)
        ttk.Button(row, text="Choose folder", command=self.choose_output).pack(side=LEFT)

        batch_row = ttk.Frame(parent)
        batch_row.pack(fill=X, pady=(6, 0))
        ttk.Label(batch_row, text="Batch folder:").pack(side=LEFT)
        self.batch_box = ttk.Combobox(batch_row, textvariable=self.batch_var, width=40, state="readonly")
        self.batch_box.pack(side=LEFT, padx=(6, 6))
        self.batch_box.bind("<<ComboboxSelected>>", self.on_batch_change)
        ttk.Button(batch_row, text="Refresh batches", command=self.refresh_batches).pack(side=LEFT)
        ttk.Button(batch_row, text="New batch", command=self.new_batch).pack(side=LEFT, padx=6)
        ttk.Label(parent, textvariable=self.batch_info, foreground="#555").pack(anchor=W, pady=(4, 0))

        note = (
            "Every generation run gets its own batch folder under batches/, holding upload_assets/ "
            "(JPEG files ready for Adobe Stock), raw/ (original model output) and adobe_stock_upload.csv.\n"
            "Select a batch above, or leave it empty to start a new one on the next Generate run. "
            "In the Adobe uploader you must still tick 'Created using generative AI tools' and, for "
            "people or property, 'People and Property are fictional'."
        )
        ttk.Label(parent, text=note, foreground="#444", justify=LEFT).pack(anchor=W, pady=(8, 10))

        actions = ttk.Frame(parent)
        actions.pack(fill=X)
        ttk.Button(actions, text="Build CSV from generated images", command=self.run_csv).pack(side=LEFT)
        ttk.Button(actions, text="Verify all JPEGs against Adobe limits", command=self.run_verify).pack(side=LEFT, padx=8)
        ttk.Button(actions, text="Check CSV before upload", command=self.run_check_csv).pack(side=LEFT)
        ttk.Button(actions, text="Open Adobe Contributor", command=lambda: webbrowser.open("https://contributor.stock.adobe.com/")).pack(side=LEFT)

        ttk.Label(parent, text="Results").pack(anchor=W, pady=(10, 2))
        self.result_box = ScrolledText(parent, height=20, wrap="word", font=("Consolas", 9))
        self.result_box.pack(fill=BOTH, expand=True)
        self.result_box.configure(state="disabled")

    # --------------------------------------------------------------- helpers
    def log(self, message: str) -> None:
        self.log_queue.put(message)

    def _drain_log(self) -> None:
        while True:
            try:
                message = self.log_queue.get_nowait()
            except queue.Empty:
                break
            self.log_box.configure(state="normal")
            self.log_box.insert(END, message + "\n")
            self.log_box.see(END)
            self.log_box.configure(state="disabled")
            self.status.set(message[:80])
        self.root.after(150, self._drain_log)

    def _set_results(self, text: str) -> None:
        self.result_box.configure(state="normal")
        self.result_box.delete("1.0", END)
        self.result_box.insert(END, text)
        self.result_box.configure(state="disabled")

    def choose_output(self) -> None:
        from tkinter import filedialog

        chosen = filedialog.askdirectory(initialdir=self.output_dir.get() or str(Path.home()))
        if chosen:
            self.output_dir.set(chosen)
            self.batch_var.set("")
            self.refresh_batches()

    def base_output_dir(self) -> Path:
        return Path(self.output_dir.get() or workflow.default_output_dir())

    def active_output_dir(self) -> Path:
        """The selected batch folder, or the base folder when none is selected."""
        base = self.base_output_dir()
        resolved = workflow.resolve_batch(base, self.batch_var.get())
        return resolved if resolved is not None else base

    def refresh_batches(self) -> None:
        base = self.base_output_dir()
        rows = workflow.list_batches(base)
        names = [row["name"] for row in rows]
        self.batch_box.configure(values=names)
        current = self.batch_var.get()
        if current not in names:
            # Never auto-select a batch: an empty choice means "start a new
            # batch", so a Generate run cannot silently reuse an old folder.
            current = ""
        self.batch_var.set(current)
        self._describe_batch()

    def on_batch_change(self, _event=None) -> None:
        self._describe_batch()

    def _describe_batch(self) -> None:
        base = self.base_output_dir()
        name = self.batch_var.get()
        if not name:
            preview = workflow.default_batch_name(self.current_model.get())
            self.batch_info.set(
                "No batch selected. The next Generate run starts a new batch "
                f"folder: {workflow.batches_root(base) / preview}"
            )
            return
        path = workflow.resolve_batch(base, name)
        if path is None:
            self.batch_info.set("That batch folder no longer exists; click Refresh batches.")
            return
        assets = workflow.count_assets(path)
        rows = len(workflow.load_manifest(path).get("rows", []))
        self.batch_info.set(f"{path}  |  {assets} image(s), {rows} metadata row(s)")

    def new_batch(self) -> None:
        self.batch_var.set("")
        self._describe_batch()
        self.log("Next generation run will start a new batch folder.")

    def open_output(self) -> None:
        path = self.active_output_dir()
        path.mkdir(parents=True, exist_ok=True)
        webbrowser.open(path.as_uri())

    def _load_concepts(self) -> None:
        for item in self.concept_tree.get_children():
            self.concept_tree.delete(item)
        self.concept_tree.tag_configure("custom", foreground="#0a6") 
        for concept_id in workflow.concept_ids():
            concept = workflow.get_concept(concept_id, self.overrides)
            tags = ("custom",) if concept_id in self.overrides else ()
            values = ("[ ]", concept["category"], concept["content_type"])
            self.concept_tree.insert("", END, iid=concept_id, text=f"{concept_id}  -  {concept['niche']}", values=values, tags=tags)

    def _toggle_concept(self, event) -> None:
        row = self.concept_tree.identify_row(event.y)
        column = self.concept_tree.identify_column(event.x)
        if not row or column != "#1":
            return
        current = self.concept_tree.set(row, "use")
        new_value = "[x]" if current != "[x]" else "[ ]"
        self.concept_tree.set(row, "use", new_value)

    def _set_all(self, include: bool) -> None:
        value = "[x]" if include else "[ ]"
        for row in self.concept_tree.get_children():
            self.concept_tree.set(row, "use", value)

    def selected_ids(self) -> list[str]:
        return [row for row in self.concept_tree.get_children() if self.concept_tree.set(row, "use") == "[x]"]

    def _on_concept_select(self, _event=None) -> None:
        selection = self.concept_tree.selection()
        if not selection:
            return
        self.selected_concept = selection[0]
        concept = workflow.get_concept(self.selected_concept, self.overrides)
        self.editor_fields["niche"].delete(0, END)
        self.editor_fields["niche"].insert(0, concept["niche"])
        self.editor_fields["title"].delete(0, END)
        self.editor_fields["title"].insert(0, concept["title"])
        self.editor_fields["category"].set(f"{concept['category']} - {concept_bank.CATEGORIES.get(int(concept['category']), '')}")
        self.editor_fields["content_type"].set(concept["content_type"])
        self.editor_fields["aspect"].delete(0, END)
        self.editor_fields["aspect"].insert(0, concept["aspect"])
        self.keywords_box.delete("1.0", END)
        self.keywords_box.insert("1.0", ", ".join(concept["keywords"]))
        self.prompts_box.delete("1.0", END)
        self.prompts_box.insert("1.0", "\n".join(concept["prompts"]))
        state = "customised" if self.selected_concept in self.overrides else "research default"
        self.editor_note.configure(text=f"Editing {self.selected_concept} ({state}).")

    def save_concept(self) -> None:
        if not self.selected_concept:
            messagebox.showinfo(APP_TITLE, "Select a concept first.")
            return
        category_text = self.editor_fields["category"].get()
        values = {
            "niche": self.editor_fields["niche"].get(),
            "title": self.editor_fields["title"].get(),
            "category": int(category_text.split(" -")[0]) if category_text else 0,
            "content_type": self.editor_fields["content_type"].get(),
            "aspect": self.editor_fields["aspect"].get(),
            "keywords": self.keywords_box.get("1.0", END),
            "prompts": self.prompts_box.get("1.0", END),
        }
        try:
            override = workflow.normalize_override(values, self.config)
        except Exception as exc:
            messagebox.showerror(APP_TITLE, f"Cannot save: {exc}")
            return
        self.overrides[self.selected_concept] = override
        workflow.save_overrides(self.overrides)
        self._load_concepts()
        self._on_concept_select()
        self.log(f"Saved changes for {self.selected_concept}.")
        messagebox.showinfo(APP_TITLE, "Changes saved.")

    def reset_concept(self) -> None:
        if not self.selected_concept:
            return
        if not messagebox.askyesno(APP_TITLE, f"Reset {self.selected_concept} to the research default?"):
            return
        self.overrides.pop(self.selected_concept, None)
        workflow.save_overrides(self.overrides)
        self._load_concepts()
        self._on_concept_select()
        self.log(f"Reset {self.selected_concept} to default.")

    def on_provider_change(self, _event=None) -> None:
        provider_id = self.provider_var.get()
        try:
            workflow.set_active_provider(self.config, provider_id)
        except ValueError as exc:
            self.log(str(exc))
            return
        default_model = workflow.provider_settings(self.config, provider_id).get("model")
        if default_model:
            self.current_model.set(default_model)
        label = workflow.provider_label(self.config, provider_id)
        self.api_key_label.set(self._api_key_label_text())
        if self.api_key.get().strip():
            self.api_key.set("")
            self.log(f"Cleared the previous provider's key from this session; paste your {label} key.")
        self.log(f"Provider set to {label}.")
        self.refresh_models()

    def _api_key_label_text(self) -> str:
        label = workflow.provider_label(self.config, self.provider_var.get())
        return f"API key for {label} (optional if already in environment):"

    def refresh_models(self) -> None:
        provider_id = self.provider_var.get()
        label = workflow.provider_label(self.config, provider_id)
        typed_key = self.api_key.get().strip()
        if not typed_key:
            self.log(f"No {label} key typed here; trying the environment key, if one is set.")

        def work() -> None:
            try:
                rows = workflow.eligible_models(self.config, typed_key, provider_id)
                self.eligible_rows = rows
                if rows:
                    self.model_box.configure(values=[row["id"] for row in rows])
                    if self.current_model.get() not in [row["id"] for row in rows]:
                        self.current_model.set(rows[0]["id"])
                    self.log(f"Loaded {len(rows)} Adobe-eligible models from {label}.")
                else:
                    self.model_box.configure(values=workflow.KNOWN_ELIGIBLE_MODELS)
                    if self.current_model.get() not in workflow.KNOWN_ELIGIBLE_MODELS:
                        self.current_model.set(workflow.KNOWN_ELIGIBLE_MODELS[0])
                    self.log(f"{label} returned no eligible models; using the built-in shortlist.")
            except Exception as exc:
                self.model_box.configure(values=workflow.KNOWN_ELIGIBLE_MODELS)
                if self.current_model.get() not in workflow.KNOWN_ELIGIBLE_MODELS:
                    self.current_model.set(workflow.KNOWN_ELIGIBLE_MODELS[0])
                self.log(f"Could not reach {label} ({exc}). Using the built-in shortlist. "
                         f"Paste your {label} API key, then click 'Refresh models' to retry.")

        self._start(work)

    def _start(self, target) -> None:
        if self.worker and self.worker.is_alive():
            messagebox.showinfo(APP_TITLE, "Another task is still running.")
            return
        self.stop_event = threading.Event()
        self.progress.start(12)
        self.status.set("Working...")

        def runner() -> None:
            try:
                target()
            except Exception as exc:
                self.log("ERROR: " + str(exc))
                self.log(traceback.format_exc(limit=3))
            finally:
                self.root.after(0, self._finish)

        self.worker = threading.Thread(target=runner, daemon=True)
        self.worker.start()

    def _finish(self) -> None:
        self.progress.stop()
        self.status.set("Ready")

    def stop_work(self) -> None:
        if self.worker and self.worker.is_alive():
            self.stop_event.set()
            self.log("Stop requested.")
        else:
            self.log("Nothing is running.")

    def run_dry_run(self) -> None:
        selected = self.selected_ids()
        if not selected:
            messagebox.showinfo(APP_TITLE, "Tick at least one concept on the Concepts tab.")
            return
        model_id = self.current_model.get()
        provider_id = self.provider_var.get()
        output = self.active_output_dir()
        selected_batch = self.batch_var.get()
        base_dir = self.base_output_dir()
        per_concept = int(self.per_concept.get())

        def work() -> None:
            usage = workflow.portfolio_usage(base_dir)
            pool = workflow.load_variation_pool()
            items = workflow.plan_items(
                self.config, selected, self.overrides, per_concept,
                used=usage["by_concept"], used_titles=usage["titles"],
                pool=pool,
            )
            workflow.save_variation_pool(pool)
            path = workflow.save_plan(items, output, model_id, provider_id)
            provider_label = workflow.provider_label(self.config, provider_id)
            lines = [f"Dry run: {len(items)} image(s) would be created with {model_id} via {provider_label}. No credits spent.", ""]
            if selected_batch:
                lines.append(f"Target batch folder: {output}")
            else:
                lines.append(
                    "Generate will create this batch folder: "
                    f"{workflow.batches_root(base_dir) / workflow.default_batch_name(model_id)}"
                )
            lines.append(f"Plan file written to: {path}")
            lines.append("")
            for item in items:
                meta = item["meta"]
                lines.append(f"{meta['filename']}\n  variation: {item['variation']}\n  title:    {meta['title']}\n  category: {meta['category']}\n  keywords: {len(meta['keywords'])}\n  prompt:   {item['prompt'][:150]}")
                if meta.get("warnings"):
                    lines.append(f"  warnings: {meta['warnings']}")
            titles = [item["meta"]["title"] for item in items]
            repeated = sorted({t for t in titles if titles.count(t) > 1})
            lines.append("")
            lines.append(f"Titles: {len(set(titles))} unique of {len(titles)} image(s).")
            if repeated:
                lines.append(
                    "These repeat because that concept's unused variations ran out: "
                    + "; ".join(repeated[:5])
                )
            text = "\n".join(lines)
            self.root.after(0, lambda: self._set_results(text))
            self.log(f"Dry run complete. Plan written to {path}")

        self._start(work)

    def run_grow(self) -> None:
        selected = self.selected_ids()
        if not selected:
            messagebox.showinfo(APP_TITLE, "Tick at least one concept on the Concepts tab.")
            return
        provider_id = self.provider_var.get()
        label = workflow.provider_label(self.config, provider_id)
        if not messagebox.askyesno(
            APP_TITLE,
            f"Ask the {label} text model for new subjects and treatments for "
            f"{len(selected)} concept(s)?\n\n"
            "This spends text tokens, not image credits, and no image is generated.\n"
            "New variations are saved and stay available for every future batch.",
        ):
            return

        def work() -> None:
            self.log(f"Growing variations for {len(selected)} concept(s) via the {label} text model.")
            summary = workflow.grow_variations(
                self.config, self.api_key.get(), selected, provider_id, self.log,
            )
            results = summary.get("results") or []
            added = sum(int(row.get("new_combinations") or 0) for row in results)
            rejected = sum(len(row.get("rejected") or []) for row in results)
            self.log(f"Growth complete: {added} new variation(s) registered, "
                     f"{rejected} suggestion(s) rejected.")
            for row in results:
                if row.get("error"):
                    self.log(f"  {row['concept']}: {row['error']}")
            if summary.get("stopped"):
                if summary.get("reason") == "credits":
                    self.log("Stopped early: the provider reports no credit for text generation.")
                else:
                    self.log("Stopped early: the provider rejected the text request. "
                             "Check the API key and the text model, then try again.")
            self.root.after(0, self._refresh_pool_note)

        self._start(work)

    def _refresh_pool_note(self) -> None:
        """Show how large the variation pool has grown."""
        stats = workflow.variation_pool_stats()
        self.pool_note.configure(
            text=(
                f"Variation pool: {stats['assigned']} registered variation(s) across "
                f"{stats['concepts']} concept(s), including {stats['subjects']} extra "
                f"subject(s) and {stats['treatments']} extra treatment(s)."
            )
        )

    def run_generate(self) -> None:
        selected = self.selected_ids()
        if not selected:
            messagebox.showinfo(APP_TITLE, "Tick at least one concept on the Concepts tab.")
            return
        model_id = self.current_model.get()
        provider_id = self.provider_var.get()
        label = workflow.provider_label(self.config, provider_id)
        per_concept = int(self.per_concept.get())
        count = len(selected) * per_concept
        if not messagebox.askyesno(APP_TITLE, f"Generate {count} image(s) with {model_id}?\n\nThis calls the {label} API and spends credits."):
            return
        if not messagebox.askyesno(APP_TITLE, "Final confirmation: start paid generation now?"):
            return

        base = self.base_output_dir()
        output = workflow.resolve_batch(base, self.batch_var.get())
        if output is None:
            output = workflow.create_batch(base, model_id)
            self.log(f"Started a new batch folder: {output}")
        else:
            existing = workflow.count_assets(output)
            if existing and not messagebox.askyesno(
                APP_TITLE,
                f"Batch '{output.name}' already holds {existing} image(s).\n\n"
                "Continue in this batch and skip files that already exist?",
            ):
                return

        def work() -> None:
            self.log(f"Starting generation via {label}: {count} image(s), model {model_id}.")
            self.log(f"Batch folder: {output}")
            summary = workflow.generate_batch(
                self.config, self.api_key.get(), model_id, selected, self.overrides,
                per_concept, output, self.log, self.stop_event,
                provider_id=provider_id, base_dir=base,
            )
            self.log(f"Finished. generated={summary['generated']} failed={summary['failed']} total={summary['rows']}")
            if summary.get("stopped_reason") == "credits":
                self.log(f"Stopped early: the provider reports no remaining credit. "
                         f"{summary['generated']} image(s) are kept in this batch.")
                self.root.after(0, lambda: self.report_no_credits(summary, output.name))
            self.root.after(0, lambda: self.after_generate(output.name))
            self.root.after(0, lambda: self._set_results(str(summary)))

        self._start(work)

    def after_generate(self, batch_name: str) -> None:
        """Show the batch that was just written so the CSV step targets it."""
        self.refresh_batches()
        if workflow.resolve_batch(self.base_output_dir(), batch_name) is not None:
            self.batch_var.set(batch_name)
            self._describe_batch()

    def report_no_credits(self, summary: dict, batch_name: str) -> None:
        """Explain a credit stop and what to do next."""
        messagebox.showwarning(
            APP_TITLE,
            "Generation stopped: the provider reports no remaining credit.\n\n"
            f"{summary.get('generated', 0)} image(s) finished and are kept in batch "
            f"'{batch_name}'.\n"
            f"{summary.get('remaining', 0)} image(s) were not attempted.\n\n"
            "Add funds, then select this same batch and press Generate again: "
            "finished files are skipped, so nothing is paid for twice.",
        )

    def run_csv(self) -> None:
        output = self.active_output_dir()

        def work() -> None:
            summary = workflow.export_csv(self.config, output, self.overrides)
            lines = [f"Wrote {len(summary['files'])} CSV file(s), {summary['total_rows']} row(s):"]
            for item in summary["files"]:
                lines.append(f"  {item['path']}  ({item['rows']} rows, {item['bytes']} bytes)")
            refreshed = summary.get("titles_refreshed") or []
            if refreshed:
                lines.append("")
                lines.append(f"Updated {len(refreshed)} stored title(s) to describe the actual image:")
                for item in refreshed:
                    lines.append(f"  {item['filename']}: {item['after']}")
            lines.append("")
            lines.append("Upload the JPEGs from upload_assets together with this CSV at contributor.stock.adobe.com.")
            lines.append("Remember the two uploader checkboxes: 'Created using generative AI tools' and 'People and Property are fictional'.")
            text = "\n".join(lines)
            self.root.after(0, lambda: self._set_results(text))
            self.log("CSV export complete.")

        self._start(work)

    def run_check_csv(self) -> None:
        """Validate the exported CSV against Adobe's documented requirements."""
        output = self.active_output_dir()

        def work() -> None:
            report = workflow.validate_csv_for_upload(self.config, output)
            lines = []
            if report["ok"]:
                lines.append(f"CSV looks good: {report['rows']} row(s), header and metadata within Adobe limits.")
            else:
                lines.append(f"Found {len(report['problems'])} problem(s) that would stop Adobe indexing this CSV:")
                for problem in report["problems"]:
                    lines.append(f"  - {problem}")
            for note in report.get("notes") or []:
                lines.append("")
                lines.append(f"Note: {note}")
            if report["ok"]:
                lines.append("")
                lines.append("Upload the JPEGs from upload_assets and this CSV in the SAME batch so Adobe can match them.")
            text = "\n".join(lines)
            self.root.after(0, lambda: self._set_results(text))
            self.log("CSV check complete: " + ("no problems found" if report["ok"] else f"{len(report['problems'])} problem(s)"))

        self._start(work)

    def run_verify(self) -> None:
        output = self.active_output_dir()

        def work() -> None:
            results = workflow.verify_assets(self.config, output)
            if not results:
                self.root.after(0, lambda: self._set_results("Nothing to verify yet."))
                return
            lines = []
            good = 0
            for item in results:
                flag = "ok" if item["ok"] else "FAIL"
                if item["ok"]:
                    good += 1
                lines.append(f"{flag:<4} {item['filename']}  {item.get('width','?')}x{item.get('height','?')}  {item.get('megapixels','?')} MP")
                if not item["ok"]:
                    lines.append(f"      {item.get('problems')}")
            lines.append("")
            lines.append(f"{good}/{len(results)} assets pass Adobe technical limits.")
            text = "\n".join(lines)
            self.root.after(0, lambda: self._set_results(text))
            self.log("Verification complete.")

        self._start(work)


def main() -> None:
    root = Tk()
    try:
        root.call("tk", "scaling", 1.25)
    except Exception:
        pass
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
