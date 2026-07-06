from datetime import datetime, timedelta

from pawpal_system import Owner, Pet, Task, Scheduler


def main() -> None:
    owner = Owner(name="Jordan")

    dog = Pet(name="Mochi", species="dog", age=4)
    cat = Pet(name="Luna", species="cat", age=2)
    owner.add_pet(dog)
    owner.add_pet(cat)

    dog.add_need(Task(
        title="Morning walk",
        description="Walk Mochi around the block.",
        duration_minutes=30,
        time="09:30",
        priority="high",
        frequency="daily",
    ))
    dog.add_need(Task(
        title="Vet visit",
        description="Take Mochi to the vet.",
        duration_minutes=45,
        time="09:30",
        priority="high",
        frequency="once",
    ))
    dog.add_need(Task(
        title="Medication",
        description="Give Mochi morning medication.",
        duration_minutes=10,
        time="07:15",
        priority="high",
        frequency="daily",
        deadline=datetime.now() + timedelta(hours=4),
    ))

    cat.add_need(Task(
        title="Feed breakfast",
        description="Serve Luna dry food and fresh water.",
        duration_minutes=15,
        time="08:00",
        priority="medium",
        frequency="daily",
    ))
    play_session = Task(
        title="Play session",
        description="Play with Luna using a feather toy.",
        duration_minutes=20,
        time="10:45",
        priority="low",
        frequency="daily",
    )
    cat.add_need(play_session)
    play_session.mark_complete()

    owner.availability = [
        (datetime.now().replace(hour=8, minute=0, second=0, microsecond=0),
         datetime.now().replace(hour=12, minute=0, second=0, microsecond=0)),
    ]

    scheduler = Scheduler(owner=owner)
    window = owner.availability[0]
    plan = scheduler.generate_plan(window)

    print("Today's Schedule")
    print("----------------")
    print("Tasks sorted by time:")
    for task in owner.sort_tasks_by_time(owner.all_tasks()):
        print(f"- {task.title} @ {task.time or 'No time'}")

    print("\nPending tasks for Mochi:")
    for task in owner.filter_tasks(completed=False, pet_name="Mochi"):
        print(f"- {task.title} @ {task.time or 'No time'}")

    conflict_warning = scheduler.detect_time_conflicts(owner.all_tasks())
    if conflict_warning:
        print(f"\n{conflict_warning}")

    if not plan:
        print("No tasks fit in the available window.")
        return

    start_time = window[0]
    for task in plan:
        end_time = start_time + timedelta(minutes=task.duration_minutes)
        print(
            f"{start_time.strftime('%H:%M')} - {end_time.strftime('%H:%M')} | "
            f"{task.title} ({task.duration_minutes} min) [{task.priority}]"
        )
        start_time = end_time

    print("\nPlan explanation:")
    print(scheduler.explain_plan(window))


if __name__ == "__main__":
    main()
