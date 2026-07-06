import streamlit as st

from pawpal_system import Owner, Pet, Scheduler, Task

st.set_page_config(page_title="PawPal+", page_icon="🐾", layout="centered")

st.title("🐾 PawPal+")

st.markdown(
    """
Welcome to the PawPal+ starter app.

This file is intentionally thin. It gives you a working Streamlit app so you can start quickly,
but **it does not implement the project logic**. Your job is to design the system and build it.

Use this app as your interactive demo once your backend classes/functions exist.
"""
)

with st.expander("Scenario", expanded=True):
    st.markdown(
        """
**PawPal+** is a pet care planning assistant. It helps a pet owner plan care tasks
for their pet(s) based on constraints like time, priority, and preferences.

You will design and implement the scheduling logic and connect it to this Streamlit UI.
"""
    )

with st.expander("What you need to build", expanded=True):
    st.markdown(
        """
At minimum, your system should:
- Represent pet care tasks (what needs to happen, how long it takes, priority)
- Represent the pet and the owner (basic info and preferences)
- Build a plan/schedule for a day that chooses and orders tasks based on constraints
- Explain the plan (why each task was chosen and when it happens)
"""
    )

st.divider()

st.subheader("Quick Demo Inputs")
owner_name = st.text_input("Owner name", value="Jordan")

if "owner" not in st.session_state or not isinstance(st.session_state.get("owner"), Owner):
    st.session_state.owner = Owner(name=owner_name)
else:
    st.session_state.owner.name = owner_name

pet_name = st.text_input("Pet name", value="Mochi")
species = st.selectbox("Species", ["dog", "cat", "other"])

st.markdown("### Tasks")
st.caption("Create a pet, then assign care tasks to it.")

if st.button("Add pet"):
    pet = Pet(name=pet_name, species=species)
    st.session_state.owner.add_pet(pet)
    st.success(f"Added {pet.name} to {st.session_state.owner.name}'s care team.")

pet_names = [pet.name for pet in st.session_state.owner.pets]
if pet_names:
    selected_pet_name = st.selectbox("Assign task to pet", pet_names)
    selected_pet = next(pet for pet in st.session_state.owner.pets if pet.name == selected_pet_name)
else:
    st.info("Add a pet first to start assigning tasks.")
    selected_pet = None

col1, col2, col3 = st.columns(3)
with col1:
    task_title = st.text_input("Task title", value="Morning walk")
with col2:
    duration = st.number_input("Duration (minutes)", min_value=1, max_value=240, value=20)
with col3:
    priority = st.selectbox("Priority", ["low", "medium", "high"], index=2)

if st.button("Add task") and selected_pet is not None:
    task = Task(title=task_title, duration_minutes=int(duration), priority=priority)
    selected_pet.add_need(task)
    st.success(f"Added '{task.title}' to {selected_pet.name}.")

if st.session_state.owner.pets:
    st.write("Current pets:")
    pet_rows = [{"Pet": pet.name, "Species": pet.species, "Tasks": len(pet.needs)} for pet in st.session_state.owner.pets]
    st.table(pet_rows)

if st.session_state.owner.all_tasks():
    st.subheader("Task Overview")
    sorted_tasks = st.session_state.owner.sort_tasks_by_time(st.session_state.owner.all_tasks())
    task_rows = [
        {
            "Task": task.title,
            "Pet": next(pet.name for pet in st.session_state.owner.pets if task in pet.needs),
            "Time": task.time or "—",
            "Priority": task.priority,
            "Status": "Completed" if task.completed else "Pending",
        }
        for task in sorted_tasks
    ]
    st.table(task_rows)

    pending_tasks = st.session_state.owner.filter_tasks(completed=False)
    if pending_tasks:
        with st.expander("Pending tasks", expanded=True):
            st.write("The following tasks are still pending:")
            for task in pending_tasks:
                st.write(f"- {task.title} ({task.time or 'No time'})")
else:
    st.info("No tasks yet. Add one above.")

st.divider()

st.subheader("Build Schedule")

if st.button("Generate schedule"):
    scheduler = Scheduler(owner=st.session_state.owner)
    conflict_warning = scheduler.detect_time_conflicts(st.session_state.owner.all_tasks())
    if conflict_warning:
        st.warning(conflict_warning)
        st.caption("Consider shifting one of the tasks to a different time so the plan stays clear for the pet owner.")

    plan = scheduler.generate_plan()
    if plan:
        st.success("Generated schedule:")
        plan_rows = [
            {
                "Order": index,
                "Task": task.title,
                "Pet": next(pet.name for pet in st.session_state.owner.pets if task in pet.needs),
                "Time": task.time or "—",
                "Priority": task.priority,
                "Duration": f"{task.duration_minutes} min",
            }
            for index, task in enumerate(plan, start=1)
        ]
        st.table(plan_rows)
        st.markdown("### Why this plan?")
        st.write(scheduler.explain_plan())
    else:
        st.info("No tasks available to schedule yet.")
