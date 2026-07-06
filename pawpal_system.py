from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Sequence, Tuple

PRIORITY_ORDER = {"high": 3, "medium": 2, "low": 1}


@dataclass
class Task:
    title: str
    duration_minutes: int
    time: str = ""
    priority: str = "medium"
    description: str = ""
    frequency: str = "once"
    completed: bool = False
    category: str = "general"
    deadline: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.now)
    parent_pet: Optional["Pet"] = field(default=None, repr=False)

    def mark_complete(self) -> None:
        """Mark the task as completed and create the next occurrence for recurring tasks."""
        self.completed = True
        if self.frequency.lower() in {"daily", "weekly"}:
            next_deadline = datetime.now() + timedelta(days=1 if self.frequency.lower() == "daily" else 7)
            self.deadline = next_deadline
            if self.parent_pet is not None:
                recurring_task = Task(
                    title=self.title,
                    duration_minutes=self.duration_minutes,
                    time=self.time,
                    priority=self.priority,
                    description=self.description,
                    frequency=self.frequency,
                    completed=False,
                    category=self.category,
                    deadline=next_deadline,
                    created_at=datetime.now(),
                    parent_pet=self.parent_pet,
                )
                self.parent_pet.add_need(recurring_task)

    def is_urgent(self) -> bool:
        """Return whether the task should be treated as urgent."""
        if self.completed:
            return False

        if self.priority.lower() == "high":
            return True

        if self.deadline:
            return self.deadline <= datetime.now() + timedelta(hours=24)

        return False

    def matches_availability(self, window: Any) -> bool:
        """Check whether the task fits the provided availability window."""
        if window is None:
            return True

        if self.deadline is None:
            return True

        if isinstance(window, tuple) and len(window) == 2:
            start, end = window
            return start <= self.deadline <= end

        return True

    def to_display_row(self) -> Dict[str, Any]:
        """Return a dictionary representation for display in the UI."""
        return {
            "title": self.title,
            "duration_minutes": self.duration_minutes,
            "priority": self.priority,
            "frequency": self.frequency,
            "completed": self.completed,
            "category": self.category,
            "deadline": self.deadline.isoformat() if self.deadline else None,
        }


@dataclass
class Pet:
    name: str
    species: str
    age: int = 0
    needs: List[Task] = field(default_factory=list)

    def add_need(self, need: Task) -> None:
        """Add a new task need to the pet."""
        need.parent_pet = self
        self.needs.append(need)

    def remove_need(self, need: Task) -> None:
        """Remove a task need from the pet."""
        self.needs = [task for task in self.needs if task is not need]

    def describe(self) -> str:
        """Return a short summary of the pet's task load."""
        pending = sum(1 for task in self.needs if not task.completed)
        return (
            f"{self.name} is a {self.age}-year-old {self.species} "
            f"with {len(self.needs)} total tasks ({pending} pending)."
        )


class Owner:
    def __init__(self, name: str, pets: Optional[List[Pet]] = None,
                 availability: Optional[Sequence[Tuple[datetime, datetime]]] = None,
                 preferences: Optional[Dict[str, Any]] = None):
        """Initialize an owner with optional pets and availability windows."""
        self.name = name
        self.pets: List[Pet] = pets or []
        self.availability = availability or []
        self.preferences = preferences or {}

    def add_pet(self, pet: Pet) -> None:
        """Add a pet to the owner's collection."""
        self.pets.append(pet)

    def remove_pet(self, pet: Pet) -> None:
        """Remove a pet from the owner's collection."""
        self.pets = [candidate for candidate in self.pets if candidate is not pet]

    def update_preferences(self, preferences: Dict[str, Any]) -> None:
        """Update the owner's stored preferences."""
        self.preferences.update(preferences)

    def all_tasks(self) -> List[Task]:
        """Return all tasks belonging to the owner's pets."""
        return [task for pet in self.pets for task in pet.needs]

    def sort_tasks_by_time(self, tasks: Optional[List[Task]] = None) -> List[Task]:
        """Sort tasks by time using a lambda key for HH:MM strings."""
        tasks = tasks if tasks is not None else self.all_tasks()
        return sorted(tasks, key=lambda task: task.time or "99:99")

    def filter_tasks(self, completed: Optional[bool] = None,
                     pet_name: Optional[str] = None) -> List[Task]:
        """Filter tasks by completion status and optionally by pet name."""
        filtered_tasks: List[Task] = []
        for pet in self.pets:
            if pet_name and pet.name.lower() != pet_name.lower():
                continue
            for task in pet.needs:
                if completed is not None and task.completed != completed:
                    continue
                filtered_tasks.append(task)
        return filtered_tasks

    def is_available(self, start_time: datetime, duration: int) -> bool:
        """Check whether the owner is free for a task during the given window."""
        if not self.availability:
            return True

        end_time = start_time + timedelta(minutes=duration)
        for window_start, window_end in self.availability:
            if window_start <= start_time and end_time <= window_end:
                return True

        return False

    def describe(self) -> str:
        """Return a summary of the owner's pets and availability."""
        return (
            f"{self.name} owns {len(self.pets)} pet(s) and "
            f"has {len(self.availability)} availability window(s)."
        )


class Scheduler:
    def __init__(self, owner: Owner, tasks: Optional[List[Task]] = None,
                 constraints: Optional[Dict[str, Any]] = None):
        """Initialize a scheduler for an owner and their tasks."""
        self.owner = owner
        self.tasks = tasks if tasks is not None else owner.all_tasks()
        self.constraints = constraints or {}

    def _priority_value(self, priority: str) -> int:
        """Convert a priority label into a numeric ranking value."""
        return PRIORITY_ORDER.get(priority.lower(), 0)

    def generate_plan(self, window: Optional[Tuple[datetime, datetime]] = None) -> List[Task]:
        """Generate a prioritized task plan for the provided window."""
        candidates = self.filter_tasks(window)
        ordered = self.sort_tasks(candidates)
        final_plan = self.resolve_conflicts(ordered, window)
        return final_plan

    def sort_tasks(self, tasks: Optional[List[Task]] = None) -> List[Task]:
        """Order tasks by priority, deadline, and duration."""
        tasks = tasks if tasks is not None else self.tasks
        return sorted(
            tasks,
            key=lambda task: (
                -self._priority_value(task.priority),
                task.deadline or datetime.max,
                task.duration_minutes,
            ),
        )

    def filter_tasks(self, window: Optional[Tuple[datetime, datetime]] = None) -> List[Task]:
        """Filter out completed tasks and any that do not fit the window."""
        candidates = [task for task in self.tasks if not task.completed]

        if window is not None:
            candidates = [task for task in candidates if task.matches_availability(window)]

        required_category = self.constraints.get("category")
        if required_category:
            candidates = [task for task in candidates if task.category == required_category]

        return candidates

    def detect_time_conflicts(self, tasks: Optional[List[Task]] = None) -> Optional[str]:
        """Return a warning message when two tasks overlap at the same time."""
        tasks = tasks if tasks is not None else self.tasks
        seen: Dict[str, List[Task]] = {}

        for task in tasks:
            if not task.time:
                continue
            seen.setdefault(task.time, []).append(task)

        for task_time, task_group in seen.items():
            if len(task_group) > 1:
                return (
                    f"Warning: overlapping tasks detected for '{task_group[0].title}' "
                    f"at {task_time}."
                )

        return None

    def resolve_conflicts(self, tasks: List[Task],
                          window: Optional[Tuple[datetime, datetime]] = None) -> List[Task]:
        """Select tasks that fit within the available time window."""
        if window is None:
            return tasks

        start, end = window
        available_minutes = int((end - start).total_seconds() / 60)
        selected: List[Task] = []
        used_minutes = 0

        for task in tasks:
            if used_minutes + task.duration_minutes <= available_minutes:
                selected.append(task)
                used_minutes += task.duration_minutes

        return selected

    def explain_plan(self, window: Optional[Tuple[datetime, datetime]] = None) -> str:
        """Return a human-readable explanation of the generated plan."""
        plan = self.generate_plan(window)
        if not plan:
            return "No tasks can be scheduled in the selected window."

        reason_lines = ["Scheduled tasks based on priority, deadline, and available time:"]
        for task in plan:
            urgency = "urgent" if task.is_urgent() else "normal"
            reason_lines.append(
                f"- {task.title} ({task.duration_minutes} min, {task.priority}, {urgency})"
            )

        return "\n".join(reason_lines)
