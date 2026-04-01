##Exercise: Understanding Project Structure

###Initial Understanding:

-This application appears to be task manager system that allows users to create ,update,and manage tasks.
-it seems to use Python as the programming language .
-The system  likely stores tasks in a file (possibly JSON) using a storage system.
-The project structure seems to separate logic into models (data structures ),storage (data handling),and manager/controller(business logic).

###Observed Technologies:
-Python
-argparse (for command-line interaction)
-datetime module(for handling dates)

###Project Structure (Estimated)
-cli.py - entry point(handles user commads)
-tasks_manager.py-main logicof the application
-models.py - defines Task,TaskStatus,TaskPriority
-storage.py - handles saving and retrieving tasks
-tasks.json- store task data

###Prompt 
I'm a junior developer who just joined this project. I've read the README but still need help understanding the project structure and technology stack.

Here's my current understanding of the project:
This application appears to be task manager system that allows users to create ,update,and manage tasks.
-it seems to use Python as the programming language .
-The system  likely stores tasks in a file (possibly JSON) using a storage system.
-The project structure seems to separate logic into models (data structures ),storage (data handling),and manager/controller(business logic).

Project structure:
-cli.py - entry point(handles user commads)
-tasks_manager.py-main logicof the application
-models.py - defines Task,TaskStatus,TaskPriority
-storage.py - handles saving and retrieving tasks
-tasks.json- store task data


Key configuration files:
didnt find any please highlight if there is any

Could you:
1. Validate my understanding and correct any misconceptions
2. Identify additional key technologies, frameworks, and libraries used
3. Explain what each main folder likely contains and its purpose
4. Point out where the application entry points are located
5. Suggest 3-5 specific questions I should ask my team to deepen my understanding

I'm particularly confused about how the storage system interects with the TaskManager and where the entry point of the application is.

After your explanation, could you suggest a small exploration exercise I could do to verify my understanding of the project structure?

###AI Interpretation:
The AI confirmed that the application is a command-line task manager built usingg python
It identified that:
-The system is a modular ,separatingg concerns into models,storage,and logic layers.
-The storage layer likely uses a JSON file to persist tasks.
-The TaskManager class acts as the core controller handling operations like creating ,updating ,and deleting tasks.

The AI also clarified that :
-The entry  point is likely a CLI script using argparse.
-Models define the structure and behaviour of tasks.


### Misconceptions:
-intially ,i thought the TaskManager handled data storage directly ,but it actually delegates that responsibility to the TaskStorage class.
-The main "manager" module is task_manager.py not tasks_manager.py
-The application is not packaged as a Python package,its set of standalone modules run via python cli.py

### Key points.
-The application likely starts from a  ClI script using argparse.
-The TashManager class is the main interface used by the entry point to interact with the system .
-The TaskParser ,parses natural languages 
-The TaskPriority.py scores or sorts tasks based on priority or due dates and tags
-The TasklistMerge ,,combines two tasks sets (conflict resolution logic)

## Key Components 
-TaskManager :
handles all business logic such as creating ,udpating,deleting tasks
-TaskStorage:
responsible for saving and retrieving  tasks from storage(likely JSON file)
-Task:
represents a single task with attributes like title ,status ,priority,and due date.
-TaskStatus:
enum representing task states 
-TaskPriority:
enum representing priority levels.

### Questions to ask team:

1. What’s the long-term plan for this tool? Is it meant primarily as a learning exercise, or is it intended to be used by real teams?

2. What scenarios are task_list_merge.py and task_parser.py intended to support? Do we have remote/secondary storage/sync planned

3. Should task data remain file-based, or are we planning to switch to a DB (SQLite / Postgres) later

4. Who is the primary user? Is it expected they’ll run the tool manually via CLI, or will it be called programmatically from other scripts/services?

5. Are there constraints on task volume (e.g., thousands of tasks), and should we worry about concurrent file writes / locking?

###Suggested Exploration Excercise:
-Try creating a task using the CLI and track how it flows through the system.
-Follow the flow :
CLI - TaskManager -TaskStorage - JSON file 
This  will help verify how components interact .



###Exercise 2:Finding Future Implimantations:

## Exercise: Feature Location – Task Export to CSV

### Initial Search:

I searched for keywords like:
- "export"
- "file"
- "save"
- "storage"

I looked into:
- storage.py → handles saving tasks
- task_manager.py → handles logic
- models.py → defines task structure

From my search, I did not find any existing export functionality.

I have looked for Data Transformation and External File Operations here is wat i have found,
-JSON serialization/deserialization found on the storage.py:
 -TaskEncoder converts Task objects to JSON 
 -TaskDecoder converts JSON back to Task objects.
-Text parsing transforms natural language strings into structured objuects
-Data merging/conflict resolution combines two tasks dictionaries with conflict resolutions

For external file operations :
-JSON File I/O that reads and deserializes to objects 


Reusable Utility Functions for File Operations 
 From Storage.py 
  -TaskEncoder 
  -TaskDecoder
  -TaskStorage.load()

From Task_list_merge.py
 -merge_task_list()
 -resolve_task_conflict


### Hypothesis:

I believe the "Task Export to CSV" feature should be implemented in the TaskStorage class because it already handles file operations.

The TaskManager class may need to be updated to call this new export function.

The models (Task) will likely not need changes, but their data will be used for export.

So:
- TaskStorage → handles writing CSV
- TaskManager → triggers export

### Appliying The Future Location Prompt
I need to work on the Task Export to CSV feature in this codebase, but I'm not sure where the code for this feature should live.

My approach so far:
- I've searched for keywords like "export", "file", "save", and "storage"
- I looked in storage.py, task_manager.py, and models.py which seemed relevant
- I think the feature might relate to TaskStorage (for file handling) and TaskManager (for triggering the export)

Project structure:
- task_manager.py
- storage.py
- models.py
- tasks.json

Based on my search, these files might be relevant, but I'm not sure:
- storage.py
- task_manager.py

Can you help me:
1. Evaluate my search approach and suggest improvements
2. Identify which files and directories most likely contain or should contain this feature
3. Suggest better search terms or patterns
4. Explain how this feature might be split across components
5. Recommend a step-by-step investigation process

Also, what patterns should I look for to confirm I’ve found the right place?

After your guidance, give me a small challenge to test my understanding.


### Answer (My Understanding):

The AI confirmed that my approach was mostly correct.

It explained that:
- File-related features should be implemented in the storage layer
- TaskStorage is the best place to add CSV export functionality
- TaskManager should call the export function when needed

The AI also suggested that:
- Searching for "save", "load", and "file operations" is effective
- Features are often split across layers (logic vs storage)

It clarified that:
- Data transformation (converting tasks to CSV format) should happen before writing to file### Feature Implementation Plan:

## To implement "Task Export to CSV":

1. Add a new method in TaskStorage:
   - export_to_csv()

2. This method will:
   - Retrieve all tasks
   - Convert them into CSV format
   - Write to a file (e.g., tasks.csv)

3. Update TaskManager:
   - Add a method that calls storage.export_to_csv()

4. (Optional) Update CLI:
   - Add a command like: export

### Affected Components:

- TaskStorage → main implementation (CSV writing)
- TaskManager → triggers export
- Task → provides data to export

### Reflection:

This exercise helped me understand how features are structured across layers.

I learned that:
- Storage handles file operations
- Manager handles business logic
- Features are not placed randomly but follow architecture

This approach helps keep the code clean and maintainable.


## Exercise 3 :Understanding Domain Model.

##Extract Domain Model:

The system is built around a task management structure with three main layers:

1. Core Entities:
- Task → represents a task with fields like title, status, priority, and due date
- TaskStatus → defines task states (TODO, IN_PROGRESS, DONE, etc.)
- TaskPriority → defines importance levels (LOW to URGENT)

2. Storage Layer:
- TaskStorage → handles saving and retrieving tasks from a JSON file
- It performs operations like add, update, delete, and filtering tasks

3. Business Logic Layer:
- TaskManager → controls how tasks are created, updated, and managed
- It handles validation, status updates, and statistics

4. Helper Utilities:
- task_parser → converts text into tasks
- task_priority → helps rank tasks
- task_list_merge → merges task lists

Overall, the system follows a modular structure where:
- Models define data
- Storage handles persistence
- Manager controls application logicTask
  ├─ uses TaskStatus
  ├─ uses TaskPriority
  ├─ saved/loaded by TaskStorage
TaskManager
  ├─ calls TaskStorage
  └─ acts on Task objects
cli.py
  └─ calls TaskManager methods

  Questions
   Is this for future sync feature (local vs remote), or learning exercise?
   Does CLI need "natural language" input
    All tasks are loaded into memory on startup; changes write back to file each time (no transactions/locking).

###Apply the Domain Understanding Prompt

### Current Understanding:

- The system models a task management application where users can create and manage tasks.
- A Task represents a unit of work with attributes like title, status, priority, and due date.
- TaskStatus and TaskPriority define the state and importance of tasks.
- TaskManager handles business logic such as creating, updating, and managing tasks.
- TaskStorage is responsible for saving and retrieving tasks from a file.

I think Task and TaskStatus are related because each task must have a current status (e.g., TODO, DONE).

The method mark_as_done() appears to represent completing a task in the system.

I’m confused about how tags are used in the system and whether they have business rules or are just simple labels.

###Prompt:
I'd like you to act as a senior developer who deeply understands our codebase's domain model. I'm a junior developer trying to make sense of the business logic and domain concepts in this application.

Here's what I've found in the codebase:
- Task class with fields like title, status, priority, due_date, tags
- TaskStatus and TaskPriority enums
- TaskManager for handling logic
- TaskStorage for saving tasks

Based on this code, my current understanding is:
- The system models a task management application where users create and manage tasks
- I think Task and TaskStatus are related because each task has a state
- The method mark_as_done() represents completing a task
- I'm confused about how tags are used and whether they follow any business rules

Could you:
1. Validate my understanding
2. Explain the domain concepts
3. Describe relationships in business terms
4. Clarify terminology
5. Connect models to user actions

Then ask me 3-5 questions to test my understanding.

Finally, suggest a simple diagram I could draw.

### Domain Understanding (My Interpretation):

The system represents a task management application where users organize and track their work.

Key domain concepts include:
- Task: a piece of work that needs to be completed
- Status: the current stage of a task (e.g., TODO, DONE)
- Priority: how important or urgent a task is
- Tags: labels used to categorize tasks

From a business perspective:
- Users create tasks to track work
- Tasks move through different statuses as they progress
- Priority helps users focus on important tasks
- Tags help group related tasks

The TaskManager acts as the controller that applies business rules, while TaskStorage handles saving data.

This separation ensures the system is organized and maintainable.

### Answers to AI Questions:

1. When a task is marked as done, its status changes to DONE and the system records the completion time.

2. Priority affects how tasks are sorted and helps users decide what to do first.

3. Overdue tasks are those whose due date has passed but are not yet completed.

### Entity Relationship (Text Diagram):

User → creates → Task  
Task → has → Status  
Task → has → Priority  
Task → has → Tags  
TaskManager → manages → Task  
TaskStorage → stores → Task

### Glossary of Domain Terms:

- Task: A unit of work to be completed
- Status: The current state of a task (e.g., TODO, DONE)
- Priority: The importance level of a task
- Due Date: The deadline for completing a task
- Overdue: A task that has passed its due date but is not completed
- Tag: A label used to categorize tasks
- TaskManager: Handles business logic for tasks
- TaskStorage: Handles saving and retrieving tasks## Exercise: Business Rule Implementation Planning

##Exercise 4:

### New Rule:
Tasks overdue for more than 7 days should be automatically marked as abandoned unless they are high priority.



### Files to Modify:

Based on my understanding, I would modify:

- task_manager.py  
  → This handles business logic and is the best place to apply rules like this.

- models.py  
  → I may need to update TaskStatus to include a new status: "ABANDONED".

- storage.py (optional)  
  → Only if changes affect how tasks are saved or retrieved.



### Planned Changes:

1. Add a new status:
   - Update TaskStatus enum to include "ABANDONED"

2. Identify overdue tasks:
   - Use the existing is_overdue() method in Task
   - Extend logic to check if overdue by more than 7 days

3. Add business rule logic:
   - In TaskManager, create a method like:
     check_and_mark_abandoned_tasks()

   - Logic:
     - Loop through all tasks
     - If task is overdue AND overdue > 7 days
     - AND priority is NOT HIGH or URGENT
     - Then mark task as ABANDONED

4. Save changes:
   - Use storage.save() after updating tasks



### Questions for the Team:

1. Should "ABANDONED" be a permanent status or can it be changed later?
2. Should HIGH priority include URGENT or only HIGH?
3. When should this rule run? (on app start, periodically, or manually?)
4. Should users be notified when a task is marked as abandoned?
5. Should abandoned tasks still appear in task lists?



### Reflection:

AI prompts helped me by:
- Identifying where business logic belongs (TaskManager)
- Understanding relationships between components
- Showing how features are split across layers

I now understand how to trace logic from models → manager → storage.



### Areas I'm Still Unsure About:

- Whether there is a scheduler or background process in the system
- How frequently business rules are expected to run
- Whether there are existing patterns for automated updates



### Next Steps to Deepen Understanding:

1. Explore how tasks are updated in TaskManager
2. Check how is_overdue() is implemented
3. Trace how data flows from TaskManager → TaskStorage
4. Try implementing a small feature (like CSV export) to practice


