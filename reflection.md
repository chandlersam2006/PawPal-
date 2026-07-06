# PawPal+ Project Reflection

## 1. System Design

**a. Initial design**

- Briefly describe your initial UML design. My UML design had three user actions that would enter the owner and pet information, then add and manage pet care tasks and generate and view a daily care schedule with explanations. 
- What classes did you include, and what responsibilities did you assign to each? The classes I include were the owner, pet, task, schedule and the planner. The owner had attributes of name, avaiability and preferences. The methods of the owner were the update_preferences, is_available and describe(). The pet had attributes of name, species, age and needs and the methods that were used are add_need, remove_need and describe(). The task had attributes of title, duration_minutes, priority, category and deadline and the methods that were used are is_urgent(), matches_availability and to_display_now(). The schedule had attributes of date, tasks, total_time and explanation and the methods that were used are add_task, remove_task, format_for_display() and summarize_reasoning(). The planner had attributes of tasks, owner, pet and constraints and the methods that were used are generate_plan(), sort_tasks(), filter_tasks(), resolve_conflicts() and explain_plan(). 

**b. Design changes**

- Did your design change during implementation? No.
- If yes, describe at least one change and why you made it.

---

## 2. Scheduling Logic and Tradeoffs

**a. Constraints and priorities**

- What constraints does your scheduler consider (for example: time, priority, preferences)?
- How did you decide which constraints mattered most?

**b. Tradeoffs**

- Describe one tradeoff your scheduler makes. One tradeoff my scheduler made was the pet visit because the pets would need appointments for checkups.
- Why is that tradeoff reasonable for this scenario? It was reasonable because pets need care for their health. 

---

## 3. AI Collaboration

**a. How you used AI**

- How did you use AI tools during this project (for example: design brainstorming, debugging, refactoring)? I used AI for brainstorming  and debugging.
- What kinds of prompts or questions were most helpful? The prompts that was the most useful were the Testing and verfication and core implemetation.

**b. Judgment and verification**

- Describe one moment where you did not accept an AI suggestion as-is. I modified a suggestion about the schedule and adding how to make the pet class more viable. 
- How did you evaluate or verify what the AI suggested? I evaluate the suggestion by adding more things to the pet class.

---

## 4. Testing and Verification

**a. What you tested**

- What behaviors did you test?
- Why were these tests important?

**b. Confidence**

- How confident are you that your scheduler works correctly?
- What edge cases would you test next if you had more time?

---

## 5. Reflection

**a. What went well**

- What part of this project are you most satisfied with?

**b. What you would improve**

- If you had another iteration, what would you improve or redesign?

**c. Key takeaway**

- What is one important thing you learned about designing systems or working with AI on this project? One important thing I learned about AI with this project is using different chat messages to navigate the project and the uses of how the chat messages.
