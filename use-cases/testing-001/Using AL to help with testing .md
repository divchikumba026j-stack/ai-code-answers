
## Part 1 : Understanding what to test 
## Exercise 1.1 : Behaviour Analysis 

##  Prompt Used :

i'm learning how to test this function, and I want to understand what behaviors I should test:


def calculate_task_score(task):
    """Calculate a priority score for a task based on multiple factors."""
    # Base priority weights
    priority_weights = {
        TaskPriority.LOW: 1,
        TaskPriority.MEDIUM: 2,
        TaskPriority.HIGH: 4,
        TaskPriority.URGENT: 6
    }

    # Calculate base score from priority
    score = priority_weights.get(task.priority, 0) * 10

    # Add due date factor (higher score for tasks due sooner)
    if task.due_date:
        days_until_due = (task.due_date - datetime.now()).days
        if days_until_due < 0:  # Overdue tasks
            score += 35
        elif days_until_due == 0:  # Due today
            score += 20
        elif days_until_due <= 2:  # Due in next 2 days
            score += 15
        elif days_until_due <= 7:  # Due in next week
            score += 10

    # Reduce score for tasks that are completed or in review
    if task.status == TaskStatus.DONE:
        score -= 50
    elif task.status == TaskStatus.REVIEW:
        score -= 15

    # Boost score for tasks with certain tags
    if any(tag in ["blocker", "critical", "urgent"] for tag in task.tags):
        score += 8

    # Boost score for recently updated tasks
    days_since_update = (datetime.now() - task.updated_at).days
    if days_since_update < 1:
        score += 5

    return score

def sort_tasks_by_importance(tasks):
    """Sort tasks by calculated importance score (highest first)."""
    task_scores = [(calculate_task_score(task), task) for task in tasks]
    # Use key parameter to tell sorted() to only compare the scores (first element of tuple)
    sorted_tasks = [task for _, task in sorted(task_scores, key=lambda x: x[0], reverse=True)]
    return sorted_tasks

def get_top_priority_tasks(tasks, limit=5):
    """Return the top N priority tasks."""
    sorted_tasks = sort_tasks_by_importance(tasks)
    return sorted_tasks[:limit]


Rather than generating tests for me, please:
1. Ask me questions about what I think this function does
2. After I answer, help identify any behaviors I missed
3. Ask me what edge cases I think should be tested
4. Help me identify additional edge cases I didn't think of
5. Ask me which test I should write first and why


## AL QUESTIONS:
## Step 1: Understanding the function

Question 1:
In your own words, what do you think calculate_task_score(task) is doing?

Think about:

Why are there different “weights” for priority (LOW, MEDIUM, HIGH, URGENT)?
Why are due dates giving extra points if a task is overdue or due soon?
Why are status values like DONE or REVIEW reducing points?
Why do tags like "blocker" or "critical" increase points?
Why does a recent update add a small bonus?

What do you think the overall goal of this function is?

## My Responses :
on this project we are asked to calculate a task score so that we see wc one is more important or more valid than the other one so here we were given a code ,,,,using different ways ,,,,first way is to use the low to urgent way ,,,, this way uses weights ,,these depend on how much they are ,,,so here we choose after doing a specific math to see the score we can use ....

then we have due dates ,,,,,on this one our task is governed by the due dates the ....the fast the task was completed the more scores  given  ,,so here we are choosing priority thru using how long are you to the due date ,,,,,the more days you have to the due date ,,the higher the score ..


## Creating a Test Plan

Based on our discussion, here’s a list of 6 test cases, including edge cases:

## Task without due date

-Verify the function still calculates a score using other factors.

## Basic priority test

-Task with LOW, MEDIUM, HIGH, URGENT priorities.
-No due date, no tags, status = None → check base score.

## Overdue task

-Task with due date in the past.
-Confirm overdue bonus (+35) is added.

## DONE status overrides other bonuses

-Task with HIGH priority, overdue, “critical” tag, recently updated, status = DONE.
-Verify status deduction reduces final score correctly.

## Tags boosting score

-Task with tags ["blocker", "urgent"]
-Check +8 points applied correctly (not doubled).

## Recently updated edge

-Task updated exactly 1 day ago → should not get +5 bonus.
-Task updated <1 day → should get +5 bonus.


## Exercise 1.2 Test Planning

Structured Test Plan Document – Task Priority Functions
## Test Objectives

Ensure that the task scoring, sorting, and top-priority selection functions work correctly, handle edge cases, and produce consistent, reliable results.

## Test Cases – Priority & Description

| Priority   | Function                   | Test Scenario                                        | Expected Outcome                                                                      |
| ---------- | -------------------------- | ---------------------------------------------------- | ------------------------------------------------------------------------------------- |
| High   | `calculate_task_score`     | Missing due date                                     | Score calculated using other factors, function does not crash                         |
| High  | `calculate_task_score`     | Base priority (LOW, MEDIUM, HIGH, URGENT)            | Score matches weight × 10                                                             |
| High   | `calculate_task_score`     | DONE status                                          | Score reduced according to status deduction, dominates other bonuses                  |
| High   | `sort_tasks_by_importance` | Tasks sorted descending by score                     | List ordered from highest to lowest score                                             |
| High  | `get_top_priority_tasks`   | Returns top N tasks                                  | Returns N highest-scored tasks; N > total tasks returns all tasks                     |
| Medium | `calculate_task_score`     | Tags boost score                                     | +8 points applied if task has “blocker”, “critical”, or “urgent” (once only)          |
| Medium | `calculate_task_score`     | Recently updated                                     | +5 points applied if updated <1 day; no bonus if ≥1 day                               |
| Medium | `sort_tasks_by_importance` | Tasks with identical scores                          | Order is consistent; no crash occurs                                                  |
| Medium | All functions              | Empty task list                                      | Function either returns empty list or raises notification (depending on project spec) |
| Low   | `calculate_task_score`     | Overdue tasks beyond today (negative days_until_due) | Bonus for overdue correctly applied                                                   |
| Low   | `calculate_task_score`     | Multiple boosting tags                               | +8 points applied only once                                                           |
| Low    | `calculate_task_score`     | Missing tags or status                               | Score calculated without crash; defaults handled                                      |


## Types of Tests

| Function                   | Test Type        | Description                                                                            |
| -------------------------- | ---------------- | -------------------------------------------------------------------------------------- |
| `calculate_task_score`     | Unit Test        | Tests isolated scoring logic, each factor independently and combined                   |
| `sort_tasks_by_importance` | Integration Test | Ensures tasks are sorted correctly using `calculate_task_score`                        |
| `get_top_priority_tasks`   | Integration Test | Ensures correct top-N tasks returned based on sorted score; tests with N > total tasks |

## Test Dependencies

-calculate_task_score → standalone, no dependencies
-sort_tasks_by_importance → depends on correct calculate_task_score logic
-get_top_priority_tasks → depends on sort_tasks_by_importance working correctly

## Expected Outcomes

| Test Scenario               | Expected Result                                                      |
| --------------------------- | -------------------------------------------------------------------- |
| Missing due date            | Score computed from priority, status, tags, recent update; no errors |
| Base priority               | LOW → URGENT produces scores 10, 20, 40, 60                          |
| DONE status                 | Score reduced by 50; may override bonuses                            |
| Tags boost                  | +8 points applied if tag present; multiple tags do not stack         |
| Recently updated            | +5 if updated <1 day, otherwise 0                                    |
| Overdue tasks               | Overdue bonus applied correctly (+35)                                |
| Multiple boosting tags      | Only +8 applied once                                                 |
| Tasks with identical scores | Ordering consistent, no errors                                       |
| Top N tasks                 | Returns correct number of tasks, in descending score                 |
| Empty task list             | Returns `[]` or raises notification depending on project rules       |
| Missing tags/status         | Score computed without crash                                         |


## Part 2: Improving a single test

## Exercise 2.1 : Writing Your first test .

## An Improved test

import unittest
from datetime import datetime, timedelta

class TestCalculateTaskScore(unittest.TestCase): 
    def test_medium_priority_no_due_no_tags_normal_status(self):
        """
        Verify that a medium-priority task with:
        - no due date
        - no tags
        - IN_PROGRESS status
        - last updated more than 1 day ago
        gets the correct base score without any bonus or penalty.
        """
        # Arrange: Create a task with MEDIUM priority, no due date, no tags, status IN_PROGRESS, updated 2 days ago
        task = Task(
            title="Test Task",
            description="Description",
            priority=TaskPriority.MEDIUM,
            due_date=None,
            tags=[]
        )
        task.status = TaskStatus.IN_PROGRESS
        task.updated_at = datetime.now() - timedelta(days=2)
        
        # Act: Calculate task score
        score = calculate_task_score(task)
        
        # Assert: Base score should match priority weight * 10; no other bonuses/penalties applied
        expected_score = 20  # MEDIUM (2) * 10
        self.assertEqual(
            score, expected_score,
            f"Expected score {expected_score} for MEDIUM priority with no due date, no tags, normal status; got {score}"
        )

    def test_medium_priority_done_status_overrides_bonus(self):
        """
        Verify that a medium-priority task with DONE status reduces the score appropriately,
        even if other potential bonuses could apply.
        """
        task = Task(
            title="Completed Task",
            description="Description",
            priority=TaskPriority.MEDIUM,
            due_date=datetime.now() - timedelta(days=1),  # overdue
            tags=["critical"]
        )
        task.status = TaskStatus.DONE
        task.updated_at = datetime.now() - timedelta(hours=12)
        
        score = calculate_task_score(task)
        
        # Calculation:
        # Base: MEDIUM → 20
        # Overdue: +35 → 55
        # DONE: -50 → 5
        # Tags: +8 → 13
        # Recent update (<1 day): +5 → 18
        expected_score = 18
        self.assertEqual(
            score, expected_score,
            f"Expected score {expected_score} for DONE medium-priority task; got {score}"
        )

if __name__ == '__main__':
    unittest.main()


## Excercise 2.2 : Learning from examples

## Due Dates Calculations 

## Comprehensive test for the due date calculations 

##import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

class TestDueDateScoring(unittest.TestCase):
    """
    This test suite focuses ONLY on the due date logic inside calculate_task_score.
    
    All other factors (status, tags, updated_at) are controlled so they do NOT
    interfere with the results.
    """

    def setUp(self):
        """
        ## Principle: Control time
        
        We define a fixed "current time" so tests are predictable and repeatable.
        """
        self.fixed_now = datetime(2026, 1, 10)

    def create_task(self, due_date):
        """
        ## Principle: Isolate what you're testing
        
        This helper ensures:
        - Same priority every time (MEDIUM → base score = 20)
        - No tags (no +8 boost)
        - Status doesn't reduce score
        - updated_at is old enough to avoid +5 boost
        
        ## This guarantees ONLY the due date affects the score.
        """
        task = Task("Task", "Desc", TaskPriority.MEDIUM, due_date, [])
        task.status = TaskStatus.IN_PROGRESS
        task.updated_at = self.fixed_now - timedelta(days=5)
        return task

    @patch("your_module.datetime")
    def test_overdue_task(self, mock_datetime):
        """
        # Tests: Overdue condition (days_until_due < 0)
        # Expected behavior: +35 bonus
        """
        # Freeze time
        mock_datetime.now.return_value = self.fixed_now
        mock_datetime.side_effect = lambda *args, **kwargs: datetime(*args, **kwargs)

        task = self.create_task(self.fixed_now - timedelta(days=1))
        score = calculate_task_score(task)

        # Base = 20, Overdue bonus = +35
        self.assertEqual(score, 55)

    @patch("your_module.datetime")
    def test_due_today(self, mock_datetime):
        """
        # Tests: Due today (days_until_due == 0)
        # Expected behavior: +20 bonus
        """
        mock_datetime.now.return_value = self.fixed_now
        mock_datetime.side_effect = lambda *args, **kwargs: datetime(*args, **kwargs)

        task = self.create_task(self.fixed_now)
        score = calculate_task_score(task)

        self.assertEqual(score, 40)

    @patch("your_module.datetime")
    def test_due_in_two_days(self, mock_datetime):
        """
        # Tests: Due within 2 days (<= 2)
        # Expected behavior: +15 bonus
        """
        mock_datetime.now.return_value = self.fixed_now
        mock_datetime.side_effect = lambda *args, **kwargs: datetime(*args, **kwargs)

        task = self.create_task(self.fixed_now + timedelta(days=2))
        score = calculate_task_score(task)

        self.assertEqual(score, 35)

    @patch("your_module.datetime")
    def test_due_in_week(self, mock_datetime):
        """
        # Tests: Due within 7 days (<= 7)
        # Expected behavior: +10 bonus
        """
        mock_datetime.now.return_value = self.fixed_now
        mock_datetime.side_effect = lambda *args, **kwargs: datetime(*args, **kwargs)

        task = self.create_task(self.fixed_now + timedelta(days=7))
        score = calculate_task_score(task)

        self.assertEqual(score, 30)

    @patch("your_module.datetime")
    def test_due_after_one_week(self, mock_datetime):
        """
        # Tests: Due AFTER 7 days (> 7)
        # Expected behavior: NO bonus
        """
        mock_datetime.now.return_value = self.fixed_now
        mock_datetime.side_effect = lambda *args, **kwargs: datetime(*args, **kwargs)

        task = self.create_task(self.fixed_now + timedelta(days=8))
        score = calculate_task_score(task)

        self.assertEqual(score, 20)

    @patch("your_module.datetime")
    def test_no_due_date(self, mock_datetime):
        """
        # Tests: No due date
        # Expected behavior: NO bonus applied
        """
        mock_datetime.now.return_value = self.fixed_now
        mock_datetime.side_effect = lambda *args, **kwargs: datetime(*args, **kwargs)

        task = self.create_task(None)
        score = calculate_task_score(task)

        self.assertEqual(score, 20)

## After our converstation i have seen that :

 This test suite follows good testing principles by fixing the current time so results are predictable, isolating the due date logic by keeping all other factors constant, and testing each condition (overdue, today, upcoming, none) separately for clarity. It uses clear, fixed dates instead of real-time values and precise assertions with exact expected scores, ensuring that even small changes in the logic (like modifying a bonus value) will cause the tests to fail and be caught immediately.

