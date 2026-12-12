"""Task selection, progress summaries and companion preferences."""
import tkinter as tk
from tkinter import messagebox, ttk

from ui_theme import CREAM, FONT, INK, LILAC, MUTED, PAPER, Card


class JournalPanel(tk.Frame):
    def __init__(self, parent, journal, on_complete, on_undo=None):
        super().__init__(parent, bg=CREAM)
        self.journal = journal
        self.on_complete = on_complete
        self.on_undo = on_undo
        self.task_ids = []
        self.rendered_rows = None
        self.summary_values = {}
        self.columnconfigure((0, 1), weight=1, uniform="journal")
        self.rowconfigure(0, weight=1)

        tasks = Card(self)
        tasks.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        tk.Label(tasks.body, text="Today’s tasks", fg=INK,
                 font=(FONT, 17, "bold")).pack(anchor="w", pady=(0, 8))
        tk.Label(tasks.body, text="Choose a task for your next focus session.",
                 fg=MUTED, wraplength=255, justify="left").pack(anchor="w")
        entry_row = tk.Frame(tasks.body)
        entry_row.pack(fill="x", pady=(10, 8))
        self.new_task = tk.Entry(entry_row, relief="flat", bd=6, bg="#f3f0ed", fg=INK)
        self.new_task.pack(side="left", fill="x", expand=True)
        self.new_task.bind("<Return>", self.add_task)
        self.add_button = ttk.Button(entry_row, text="Add", style="Primary.TButton",
                                     command=self.add_task)
        self.add_button.pack(side="left", padx=(6, 0))
        self.task_list = tk.Listbox(tasks.body, height=7, bd=0, highlightthickness=0,
                                    bg="#f8f5f1", fg=INK, selectbackground="#e3d6ed",
                                    selectforeground=INK, exportselection=False)
        self.task_list.pack(fill="both", expand=True)
        self.task_list.bind("<<ListboxSelect>>", self.show_task_details)
        actions = tk.Frame(tasks.body)
        actions.pack(fill="x", pady=(9, 0))
        self.complete_button = ttk.Button(actions, text="Mark complete", style="Quiet.TButton",
                                          command=self.complete_task)
        self.complete_button.pack(side="left")
        self.undo_button = ttk.Button(actions, text="Undo", style="Quiet.TButton",
                                      command=self.undo_task)
        self.undo_button.pack(side="left", padx=(6, 0))
        self.feedback = tk.Label(tasks.body, fg=MUTED, wraplength=250, justify="left")
        self.feedback.pack(anchor="w", pady=(5, 0))

        progress = Card(self, LILAC)
        progress.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        tk.Label(progress.body, text="Study progress", bg=LILAC, fg=INK,
                 font=(FONT, 17, "bold")).pack(anchor="w", pady=(0, 10))
        self.summaries = {}
        summary_row = tk.Frame(progress.body, bg=LILAC)
        summary_row.pack(fill="x")
        summary_row.columnconfigure((0, 1), weight=1, uniform="summary")
        for column, (days, title) in enumerate(((1, "Today"), (7, "Last 7 days"))):
            summary_card = Card(summary_row, PAPER, padding=9)
            summary_card.grid(row=0, column=column, sticky="nsew",
                              padx=(0, 4) if column == 0 else (4, 0))
            tk.Label(summary_card, text=title, bg=PAPER, fg=INK,
                     font=(FONT, 10, "bold")).pack(anchor="w")
            label = tk.Label(summary_card, bg=PAPER, fg=INK, justify="left", anchor="w")
            label.pack(fill="x")
            self.summaries[days] = label
        self.make_task_details(progress.body)
        self.refresh_tasks()
        self.refresh_summary()

    def make_task_details(self, parent):
        tk.Label(parent, text="Selected task", bg=LILAC, fg=INK,
                 font=(FONT, 11, "bold")).pack(anchor="w", pady=(14, 3))
        tk.Label(parent, text="Task name", bg=LILAC, fg=MUTED).pack(anchor="w")
        self.title_input = tk.Entry(parent, relief="flat", bd=5, bg=PAPER, fg=INK)
        self.title_input.pack(fill="x", pady=(1, 5))
        self.title_input.bind("<Return>", self.save_task_details)
        fields = tk.Frame(parent, bg=LILAC)
        fields.pack(fill="x")
        fields.columnconfigure((0, 1), weight=1)
        tk.Label(fields, text="Due (YYYY-MM-DD)", bg=LILAC, fg=MUTED).grid(
            row=0, column=0, sticky="w")
        tk.Label(fields, text="Priority", bg=LILAC, fg=MUTED).grid(
            row=0, column=1, sticky="w", padx=(6, 0))
        self.due_input = tk.Entry(fields, width=12, relief="flat", bd=5, bg=PAPER, fg=INK)
        self.due_input.grid(row=1, column=0, sticky="ew")
        self.priority_box = ttk.Combobox(fields, state="readonly",
                                         values=("Normal", "Urgent"), width=8)
        self.priority_box.grid(row=1, column=1, sticky="ew", padx=(6, 0))
        actions = tk.Frame(parent, bg=LILAC)
        actions.pack(fill="x", pady=(6, 0))
        self.details_button = ttk.Button(actions, text="Save changes", style="Primary.TButton",
                                         command=self.save_task_details)
        self.details_button.pack(side="left")
        self.delete_button = ttk.Button(actions, text="Delete task", style="Quiet.TButton",
                                        command=self.delete_task)
        self.delete_button.pack(side="left", padx=(6, 0))
        self.details_feedback = tk.Label(parent, bg=LILAC, fg=MUTED, wraplength=270,
                                         justify="left")
        self.details_feedback.pack(anchor="w", pady=(2, 0))

    def show_task_details(self, event=None):
        task = self.journal.tasks.get(self.selected_task_id())
        for field, value in ((self.title_input, task["title"] if task else ""),
                             (self.due_input, (task.get("due") or "") if task else "")):
            field.config(state="normal")
            field.delete(0, "end")
            field.insert(0, value)
            field.config(state="normal" if task else "disabled")
        self.priority_box.set(task.get("priority", "Normal") if task else "Normal")
        self.priority_box.config(state="readonly" if task else "disabled")
        self.details_button.config(state="normal" if task else "disabled")
        self.delete_button.config(state="normal" if task else "disabled")
        self.details_feedback.config(text=self.journal.due_label(task) if task else "")

    def save_task_details(self, event=None):
        try:
            saved = self.journal.update_details(self.selected_task_id(),
                                                self.due_input.get(), self.priority_box.get(),
                                                title=self.title_input.get())
        except ValueError as error:
            self.details_feedback.config(text=str(error))
            return
        if saved:
            self.refresh_tasks()
            self.feedback.config(text="Task updated.")

    def delete_task(self):
        task_id = self.selected_task_id()
        task = self.journal.tasks.get(task_id)
        if task is None:
            return
        confirmed = messagebox.askyesno("Delete task", f"Delete \"{task['title']}\"?",
                                        default="no", parent=self.winfo_toplevel())
        if confirmed and self.journal.delete_task(task_id):
            self.refresh_tasks()
            self.refresh_summary()
            self.feedback.config(text="Task deleted.")

    def selected_task_id(self):
        selection = self.task_list.curselection()
        return self.task_ids[selection[0]] if selection else None

    def selected_open_task(self):
        task_id = self.selected_task_id()
        task = self.journal.tasks.get(task_id)
        return task_id if task and not task["completed"] else None

    def add_task(self, event=None):
        try:
            task_id = self.journal.add_task(self.new_task.get())
        except ValueError as error:
            self.feedback.config(text=str(error))
            return
        self.new_task.delete(0, "end")
        self.feedback.config(text="Selected for your next session.")
        self.refresh_tasks(task_id)

    def complete_task(self):
        task_id = self.selected_task_id()
        if not self.journal.complete_task(task_id):
            self.feedback.config(text="Select an unfinished task.")
            return
        self.refresh_tasks()
        self.refresh_summary()
        self.feedback.config(text="Task complete!")
        self.on_complete()

    def undo_task(self):
        if not self.journal.undo_complete(self.selected_task_id()):
            self.feedback.config(text="Select a completed task.")
            return
        self.refresh_tasks()
        self.refresh_summary()
        self.feedback.config(text="Task reopened.")
        if self.on_undo is not None:
            self.on_undo()

    def refresh_tasks(self, selected=None):
        rows = []
        for task_id, task in self.journal.visible_tasks():
            prefix = "✓" if task["completed"] else "○"
            minutes = task.get("focus", 0) // 60
            duration = f"  ({minutes}m)" if minutes else ""
            urgent = "! " if task.get("priority") == "Urgent" else ""
            due = f"  |  {self.journal.due_label(task)}" if task.get("due") else ""
            rows.append((task_id, f"{prefix}  {urgent}{task['title']}{duration}{due}"))
        if rows == self.rendered_rows and selected is None:
            return

        selected = selected or self.selected_task_id()
        self.rendered_rows = rows
        self.task_ids = [task_id for task_id, _ in rows]
        self.task_list.delete(0, "end")
        if rows:
            self.task_list.insert("end", *(label for _, label in rows))
        if selected in self.task_ids:
            index = self.task_ids.index(selected)
            self.task_list.selection_set(index)
            self.task_list.see(index)
        self.show_task_details()

    def refresh_summary(self):
        for days, label in self.summaries.items():
            summary = self.journal.summary(days)
            if self.summary_values.get(days) == summary:
                continue
            self.summary_values[days] = summary
            seconds, sessions, tasks = summary
            hours, minutes = divmod(seconds // 60, 60)
            label.config(text=f"{hours}h {minutes:02d}m focus\n"
                              f"{sessions} sessions\n{tasks} tasks")
