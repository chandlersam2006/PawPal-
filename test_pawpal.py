from datetime import datetime

from pawpal_system import Owner, Pet, Scheduler, Task


def test_mark_complete_updates_status() -> None:
    task = Task(title="Feed pet", duration_minutes=10)

    task.mark_complete()

    assert task.completed is True


def test_adding_task_increases_pet_task_count() -> None:
    pet = Pet(name="Mochi", species="dog")
    task = Task(title="Walk", duration_minutes=15)

    pet.add_need(task)

    assert len(pet.needs) == 1


def test_sort_tasks_by_time_orders_by_time_string() -> None:
    owner = Owner(name="Jordan")
    pet = Pet(name="Mochi", species="dog")
    owner.add_pet(pet)
    pet.add_need(Task(title="Dinner", duration_minutes=15, time="09:30"))
    pet.add_need(Task(title="Walk", duration_minutes=20, time="07:15"))
    pet.add_need(Task(title="Feed", duration_minutes=10, time="08:00"))

    sorted_tasks = owner.sort_tasks_by_time(owner.all_tasks())

    assert [task.title for task in sorted_tasks] == ["Walk", "Feed", "Dinner"]


def test_filter_tasks_by_completion_and_pet_name() -> None:
    owner = Owner(name="Jordan")
    pet = Pet(name="Mochi", species="dog")
    other_pet = Pet(name="Luna", species="cat")
    owner.add_pet(pet)
    owner.add_pet(other_pet)

    pending_task = Task(title="Walk", duration_minutes=20, time="08:00")
    completed_task = Task(title="Feed", duration_minutes=10, time="07:00")
    completed_task.mark_complete()

    pet.add_need(pending_task)
    other_pet.add_need(completed_task)

    filtered_tasks = owner.filter_tasks(completed=False, pet_name="Mochi")

    assert filtered_tasks == [pending_task]


def test_recurring_task_creates_next_occurrence_when_completed() -> None:
    pet = Pet(name="Mochi", species="dog")
    task = Task(title="Walk", duration_minutes=20, time="08:00", frequency="daily")
    pet.add_need(task)

    task.mark_complete()

    assert task.completed is True
    assert len(pet.needs) == 2
    next_task = pet.needs[-1]
    assert next_task.title == "Walk"
    assert next_task.completed is False
    assert next_task.frequency == "daily"


def test_pet_with_no_tasks_reports_empty_load() -> None:
    pet = Pet(name="Mochi", species="dog")

    assert "0 total tasks (0 pending)" in pet.describe()


def test_scheduler_detects_conflicts_for_tasks_at_same_time() -> None:
    owner = Owner(name="Jordan")
    pet = Pet(name="Mochi", species="dog")
    owner.add_pet(pet)
    pet.add_need(Task(title="Walk", duration_minutes=20, time="08:00"))
    pet.add_need(Task(title="Feed", duration_minutes=10, time="08:00"))

    scheduler = Scheduler(owner=owner)

    assert scheduler.detect_time_conflicts(owner.all_tasks()) is not None


def test_scheduler_prioritizes_tasks_within_available_window() -> None:
    owner = Owner(name="Jordan")
    pet = Pet(name="Mochi", species="dog")
    owner.add_pet(pet)
    pet.add_need(Task(title="Vet", duration_minutes=30, priority="high", deadline=datetime(2026, 7, 6, 11, 0)))
    pet.add_need(Task(title="Feed", duration_minutes=10, priority="low", deadline=datetime(2026, 7, 6, 11, 30)))

    scheduler = Scheduler(owner=owner)
    plan = scheduler.generate_plan(window=(datetime(2026, 7, 6, 9, 0), datetime(2026, 7, 6, 12, 0)))

    assert [task.title for task in plan] == ["Vet", "Feed"]
