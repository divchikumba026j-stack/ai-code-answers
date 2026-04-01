## Python :
### Exercise 1: Task Priority Sorting Algorithm.
### Using Prompt 1: Understand an Algorithm Through Step-by-Step Analysis1:


I'm trying to understand this algorithm/function in our codebase:

def calculate_task_score(task):
    """Calculate a priority score for a task based on multiple factors."""
    priority_weights = {
        TaskPriority.LOW: 1,
        TaskPriority.MEDIUM: 2,
        TaskPriority.HIGH: 4,
        TaskPriority.URGENT: 6
    }

    score = priority_weights.get(task.priority, 0) * 10

    if task.due_date:
        days_until_due = (task.due_date - datetime.now()).days
        if days_until_due < 0:
            score += 35
        elif days_until_due == 0:
            score += 20
        elif days_until_due <= 2:
            score += 15
        elif days_until_due <= 7:
            score += 10

    if task.status == TaskStatus.DONE:
        score -= 50
    elif task.status == TaskStatus.REVIEW:
        score -= 15

    if any(tag in ["blocker", "critical", "urgent"] for tag in task.tags):
        score += 8

    days_since_update = (datetime.now() - task.updated_at).days
    if days_since_update < 1:
        score += 5

    return score

def sort_tasks_by_importance(tasks):
    task_scores = [(calculate_task_score(task), task) for task in tasks]
    sorted_tasks = [task for _, task in sorted(task_scores, reverse=True)]
    return sorted_tasks

def get_top_priority_tasks(tasks, limit=5):
    sorted_tasks = sort_tasks_by_importance(tasks)
    return sorted_tasks[:limit]


Based on my current understanding:

1. I think this function is trying to rank and prioritize tasks by assigning each task a score based on factors like priority level, due date, status, tags, and recent updates.

2. The inputs seem to be a list of task objects (each with attributes like priority, due_date, status, tags, and updated_at), and it returns a sorted list of tasks based on their calculated importance score, or the top N tasks when using the final function.

3. I'm particularly confused about:
   - Why specific values like +35, +20, and -50 were chosen
   - How different factors interact (e.g., overdue but completed tasks)
   - Whether this scoring system could lead to unexpected rankings in edge cases


Could you help me understand this by:

1. Breaking down the algorithm into key sections with their purposes  
2. Walking through a simple example execution with concrete values  
3. Explaining the core technique/pattern being used here  
4. Highlighting any non-obvious optimizations or tricks  

After your explanation, could you ask me 2-3 targeted questions that would test my understanding of this algorithm's:

- Underlying principles  
- Edge cases  
- Performance characteristics  

This will help me make sure I've really grasped how it works.

##Al vs My Understanding:


Before using AI, the algorithm looked like a series of unrelated conditions and numbers.

After the explanation, I now understand that:

-Each condition contributes to a structured scoring model
-The numbers represent weights that reflect importance
-The algorithm is intentionally designed to simulate how humans prioritize tasks

## Difficult Aspects to understand even after Al explanation :

Some aspects were still difficult to fully understand:

  -The reasoning behind specific scoring values (e.g., +35, -50)
  -How different factors interact in edge cases
  -Predicting outcomes when tasks have conflicting attributes (e.g., overdue but completed)

## How I will Explain This Algorithm to another jnr developer

“This algorithm assigns each task a score based on how important and urgent it is. It increases the score for high priority, urgent deadlines, and critical tags, and decreases the score for completed tasks. Then it sorts all tasks so the most important ones appear first.”

## Testing My Understanding with AI

I validated my understanding by asking questions such as:

What happens when a task is both overdue and completed?
Which factor has the greatest impact on the score?
Can a task have a negative score?

## Improvements needed:

Based on my understanding, the algorithm could be improved by:

 -Making scoring values configurable instead of  hardcoded
 -Reducing repeated calls to get the current time (performance improvement)
 -Handling missing data (e.g., tasks without due dates) more explicitly
 -Using constants or enums for tags instead of hardcoded strings

Insight:
These changes would improve maintainability, flexibility, and performance.

### Exercise 2: Task Text Parser:

## The Prompt :Decipher Code with Unclear Intent or Poor Documentation

I need help understanding the intent behind this poorly documented/named code:

def parse_task_from_text(text):
      """
    Parse free-form text to extract task properties.

    Examples of format it can parse:
    "Buy milk @shopping !2 #tomorrow"
    "Finish report for client XYZ !urgent #friday #work @project"

    Where:
    - Basic text is the task title
    - @tag adds a tag
    - !N sets priority (1=low, 2=medium, 3=high, 4=urgent)
    - !urgent/!high/!medium/!low sets priority by name
    - #date sets a due date
    """

Here's what I've figured out so far:
- This code appears in the task creation flow where user input is processed into a task object
- It seems to be called when a user submits a task in free-form text
- I can see it's manipulating strings, lists (tags), and date objects
- The variable names suggest it might be parsing and extracting structured data like priority, tags, and due dates from the input text

Please help me by:
1. Suggesting better names for functions/variables that reflect their likely purpose
2. Identifying the programming patterns or techniques being used
3. Creating pseudocode that reveals the underlying intent
4. Drafting documentation comments that would make this code understandable

Then, please share 3-4 questions I should ask myself to validate whether my new understanding is correct. These questions should help me check my understanding against the rest of the codebase and application behavior.

Finally, what are some small, safe experiments I could run to verify how this code actually behaves without disrupting the system?



## Al explaination that changed my understanding:
Before:

-The code looked like a mix of regex and string replacements
-It wasn’t clear how all parts connected

After:

-I understand it as a structured parsing pipeline
-Each section has a specific role
-The flow is intentional and organized


## What Was Still Difficult
-Understanding regex expressions in detail
-Predicting behavior when multiple similar tokens exist
-Knowing which extracted value takes priority in conflicts

## How I will Explain this to a Junior Developer:

This function takes messy user input and cleans it up by extracting useful information like priority, tags, and dates. It removes those parts from the text and builds a structured task object from them.

## Validating My Understanding

To confirm my understanding, I should ask:

Does this function always return a valid task even with incomplete input?
What happens if multiple priorities or dates are included?
Does removing tokens ever break the original meaning of the task?
Is this function used consistently across all task creation points?


## Safe Experiments to Test Behavior
-Input text with multiple tags → check if all are captured
-Input conflicting priorities → see which one is used
-Input invalid date → verify fallback behavior
-Input no markers → confirm defaults are applied

Insight:
-Testing edge cases helps confirm actual behavior vs expected behavior.

## Exercise 3:Task List Merging(two-way Sync):

## Prompt 3: Understand Complex Logic and Control Flow:
I need help understanding the intent behind this poorly documented/named code:

def merge_task_lists(local_tasks, remote_tasks):

    def resolve_task_conflict(local_task, remote_task):
    """
    Resolve conflicts between two versions of the same task.

    Returns:
        tuple: (
            merged task,
            should_update_local (bool),
            should_update_remote (bool)
        )
    """

Here's what I've figured out so far:
- This code appears in the synchronization layer where local and remote task data need to be merged
- It seems to be called when syncing tasks between two systems (e.g., local app and server)
- I can see it's manipulating dictionaries of tasks, comparing timestamps, and tracking updates
- The variable names suggest it might be merging task lists and resolving conflicts between different versions of the same task

Please help me by:
1. Suggesting better names for functions/variables that reflect their likely purpose
2. Identifying the programming patterns or techniques being used
3. Creating pseudocode that reveals the underlying intent
4. Drafting documentation comments that would make this code understandable

Then, please share 3-4 questions I should ask myself to validate whether my new understanding is correct. These questions should help me check my understanding against the rest of the codebase and application behavior.

Finally, what are some small, safe experiments I could run to verify how this code actually behaves without disrupting the system?How My Understanding Improved


## How My Understanding Improved:
Before:

The code looked complex with many conditions
It was hard to follow how decisions were made

After:

I see it as a structured decision system
Each case (local only, remote only, both) is clearly handled
Conflict resolution follows predictable rules

## hallenges and Difficult Areas
-Understanding how multiple rules interact (e.g., timestamp vs completion)
-Tracking when both local and remote need updates
-Predicting behavior in complex edge cases


## How I Would Explain This Algorithm

“This algorithm compares tasks from two sources and merges them into one consistent list. If a task exists in only one place, it copies it. If it exists in both, it decides which version to keep based on the latest update or completion status. It also keeps track of what needs to be updated on each side.”To confirm my understanding, I would ask:


## Validating My Understanding

-What happens if both tasks are updated at the same time?
-Does completion always override other changes?
-Can both local and remote require updates at the same time?
-Are there cases where data could be lost during merging?

## Safe Experiments
-Modify a task locally only → check if it syncs to remote
-Modify a task remotely only → check if it syncs to local
-Change both sides differently → observe conflict resolution
-Add different tags on both sides → verify tag merging

## Insight:
Testing real scenarios helps confirm the algorithm’s behavior

## Possible Improvements

-Handle simultaneous updates more explicitly (tie-breaking rules)
-Log conflict decisions for debugging
-Make conflict rules configurable
-Optimize performance for large task lists

## Key Learning Points
-Synchronization requires both data merging and conflict resolution
-Timestamps are a common way to resolve conflicts
-Business rules (like completion priority) can override general logic
-Tracking updates separately is critical for system consistency