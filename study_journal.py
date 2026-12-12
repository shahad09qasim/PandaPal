"""Persistent tasks and study totals grouped by local calendar date."""
from datetime import date, timedelta
from uuid import uuid4


class StudyJournal:
    def __init__(self, settings, today=date.today):
        self.settings = settings
        self.today = today
        saved = settings.get("journal")
        data = saved if isinstance(saved, dict) else {}
        tasks = data.get("tasks")
        days = data.get("days")
        self.tasks = dict(tasks) if isinstance(tasks, dict) else {}
        self.days = dict(days) if isinstance(days, dict) else {}

    def save(self):
        self.settings.set("journal", {"tasks": self.tasks, "days": self.days})

    @staticmethod
    def clean_title(title):
        title = title.strip()
        if not 1 <= len(title) <= 100:
            raise ValueError("Enter a task between 1 and 100 characters.")
        return title

    def add_task(self, title):
        title = self.clean_title(title)
        task_id = uuid4().hex
        self.tasks[task_id] = {"title": title, "completed": None, "focus": 0}
        self.save()
        return task_id

    def complete_task(self, task_id):
        task = self.tasks.get(task_id)
        if task is None or task["completed"]:
            return False
        task["completed"] = self.today().isoformat()
        self.save()
        return True

    def undo_complete(self, task_id):
        task = self.tasks.get(task_id)
        if not task or not task["completed"]:
            return False
        task["completed"] = None
        self.save()
        return True

    def update_details(self, task_id, due, priority, title=None):
        task = self.tasks.get(task_id)
        if task is None:
            return False
        due = due.strip()
        try:
            if due and date.fromisoformat(due).isoformat() != due:
                raise ValueError()
        except ValueError as error:
            raise ValueError("Use YYYY-MM-DD for the due date.") from error
        if priority not in ("Normal", "Urgent"):
            raise ValueError("Choose Normal or Urgent.")
        title = task["title"] if title is None else self.clean_title(title)
        task.update(title=title, due=due or None, priority=priority)
        self.save()
        return True

    def delete_task(self, task_id):
        task = self.tasks.pop(task_id, None)
        if task is None:
            return False
        # Preserve historical totals after the individual task is removed.
        if task["completed"]:
            day = self.days.setdefault(task["completed"], {"focus": 0, "sessions": 0})
            day["removed_completions"] = day.get("removed_completions", 0) + 1
        self.save()
        return True

    def visible_tasks(self):
        today = self.today().isoformat()
        visible = [(task_id, task) for task_id, task in self.tasks.items()
                   if task["completed"] in (None, today)]
        return sorted(visible, key=lambda item: (
            bool(item[1]["completed"]),
            item[1].get("due") or date.max.isoformat(),
            item[1].get("priority") != "Urgent",
        ))

    def due_label(self, task):
        due = task.get("due")
        if not due:
            return "No deadline"
        remaining = (date.fromisoformat(due) - self.today()).days
        if remaining == 0:
            return "Due today"
        if remaining < 0:
            return f"{-remaining}d overdue"
        return f"Due in {remaining}d"

    def record(self, focus_seconds=0, sessions=0, task_id=None):
        day = self.days.setdefault(self.today().isoformat(), {"focus": 0, "sessions": 0})
        day["focus"] += focus_seconds
        day["sessions"] += sessions
        task = self.tasks.get(task_id)
        if task is not None and focus_seconds:
            task["focus"] = task.get("focus", 0) + focus_seconds

    def summary(self, days):
        today = self.today()
        dates = {(today - timedelta(days=offset)).isoformat() for offset in range(days)}
        totals = [self.days.get(day, {}) for day in dates]
        return (sum(day.get("focus", 0) for day in totals),
                sum(day.get("sessions", 0) for day in totals),
                sum(task["completed"] in dates for task in self.tasks.values())
                + sum(day.get("removed_completions", 0) for day in totals))
