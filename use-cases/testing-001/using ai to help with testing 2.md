## Part 3 : TDD Practice.

## Exercise 3.1 : TDD for a new feture
## Add : tasks assigned to the current user should get a score boost of +12.

# Boost score for tasks assigned to the current user
if getattr(task, "assigned_to", None) == get_current_user():
    score += 12

## Following the TDD process : Write a failing test for the new future 
## failing test :
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

class TestAssignedUserScoring(unittest.TestCase):

    @patch("your_module.get_current_user")
    def test_task_assigned_to_current_user_gets_bonus(self, mock_get_user):
        """
        Test that a task assigned to the current user gets +12 score.
        """

        # Mock current user
        mock_get_user.return_value = "Tatenda"

        # Create task assigned to same user
        task = Task("Task", "Desc", TaskPriority.MEDIUM, None, [])
        task.assigned_to = "Tatenda"
        task.status = TaskStatus.IN_PROGRESS
        task.updated_at = datetime.now() - timedelta(days=5)

        score = calculate_task_score(task)

        # Base = 20, Assigned bonus = +12
        self.assertEqual(score, 32)

## Implementing it to make it pass:
if getattr(task, "assigned_to", None) == get_current_user():
    score += 12

## Refactoring if necessary
assigned_user = getattr(task, "assigned_to", None)
current_user = get_current_user()

if assigned_user == current_user:
    score += 12

## The next test (optional)
@patch("your_module.get_current_user")
def test_task_not_assigned_to_current_user_gets_no_bonus(self, mock_get_user):
    """
    Task assigned to someone else should NOT get +12.
    """

    mock_get_user.return_value = "Tatenda"

    task = Task("Task", "Desc", TaskPriority.MEDIUM, None, [])
    task.assigned_to = "SomeoneElse"
    task.status = TaskStatus.IN_PROGRESS
    task.updated_at = datetime.now() - timedelta(days=5)

    score = calculate_task_score(task)

    self.assertEqual(score, 20)  # No bonus

## Exercise 3.2 
## TDD for bug fix:


# The bug idea ..if "days since update" is calculated incorrectly for example using hrs,seconds or wrong units then a task updated a few hrs ago might be treated as 1 day old wc means it wont get a +5 boost wc is should be.

## Failig Test (Bud Demo)

import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

class TestUpdatedAtBug(unittest.TestCase):

    @patch("your_module.datetime")
    def test_recent_update_within_same_day_gets_boost(self, mock_datetime):
        """
        A task updated a few hours ago should be considered < 1 day old
        and receive the +5 boost.
        
        This test will FAIL if the calculation is incorrect.
        """

        fixed_now = datetime(2026, 1, 10, 12, 0, 0)
        mock_datetime.now.return_value = fixed_now
        mock_datetime.side_effect = lambda *args, **kwargs: datetime(*args, **kwargs)

        # Updated 2 hours ago (same day)
        task = Task("Task", "Desc", TaskPriority.MEDIUM, None, [])
        task.status = TaskStatus.IN_PROGRESS
        task.updated_at = fixed_now - timedelta(hours=2)

        score = calculate_task_score(task)

        # Base = 20, recent update bonus = +5
        self.assertEqual(score, 25)

This code incorrectly calculates days ,it rounds then up ,using wrong units,dividing days incorrectly

This test fails which confirms the bug.
  the wrong part in Python ..

if days_since_update < 1: it wont trigger


to correct fix the bug we use 

days_since_update = (datetime.now() - task.updated_at).days

## Adding another test : Strong one 

@patch("your_module.datetime")
def test_update_older_than_one_day_gets_no_boost(self, mock_datetime):
    """
    Task updated more than 24 hours ago should NOT get +5.
    """

    fixed_now = datetime(2026, 1, 10, 12, 0, 0)
    mock_datetime.now.return_value = fixed_now
    mock_datetime.side_effect = lambda *args, **kwargs: datetime(*args, **kwargs)

    task = Task("Task", "Desc", TaskPriority.MEDIUM, None, [])
    task.status = TaskStatus.IN_PROGRESS
    task.updated_at = fixed_now - timedelta(days=1, hours=1)

    score = calculate_task_score(task)

    self.assertEqual(score, 20)  # no +5

This test gives us the correct output ,and the ones jus over 1 day must not get a boost.


## Part 4 : Integration Testing 

## Exercise 4.1 : Testing the full Workflow 

-Below is a integration test that test the real behaviour and uses the full pipeline .
-It uses real data compinations like priorities difference,due dates effects,mixed ordering
-It also varifies both correctness of order and correctness of filtering 

##

import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

class TestTaskPriorityIntegration(unittest.TestCase):
    """
    Integration test for:
    - calculate_task_score
    - sort_tasks_by_importance
    - get_top_priority_tasks
    working together
    """

    @patch("your_module.datetime")
    def test_full_task_priority_flow(self, mock_datetime):
        """
        This test verifies that:
        1. Tasks are scored correctly
        2. Tasks are sorted by score (highest first)
        3. Only top N tasks are returned
        """

        #  Fix time for consistency
        fixed_now = datetime(2026, 1, 10)
        mock_datetime.now.return_value = fixed_now
        mock_datetime.side_effect = lambda *args, **kwargs: datetime(*args, **kwargs)

        #  Create tasks with different characteristics 

        #  Highest priority: URGENT + overdue
        task1 = Task("Urgent Overdue", "Desc", TaskPriority.URGENT,
                     fixed_now - timedelta(days=1), [])
        task1.status = TaskStatus.IN_PROGRESS
        task1.updated_at = fixed_now - timedelta(days=5)

        #  High priority: HIGH + due today
        task2 = Task("High Today", "Desc", TaskPriority.HIGH,
                     fixed_now, [])
        task2.status = TaskStatus.IN_PROGRESS
        task2.updated_at = fixed_now - timedelta(days=5)

        #  Medium task: no due date
        task3 = Task("Medium Task", "Desc", TaskPriority.MEDIUM,
                     None, [])
        task3.status = TaskStatus.IN_PROGRESS
        task3.updated_at = fixed_now - timedelta(days=5)

        #  Low priority
        task4 = Task("Low Task", "Desc", TaskPriority.LOW,
                     None, [])
        task4.status = TaskStatus.IN_PROGRESS
        task4.updated_at = fixed_now - timedelta(days=5)

        tasks = [task3, task4, task2, task1]  # shuffled order

        # --- Run full pipeline ---
        top_tasks = get_top_priority_tasks(tasks, limit=3)

        # --- Assertions ---

        #  Check correct number returned
        self.assertEqual(len(top_tasks), 3)

        #  Check correct ORDER (most important first)
        self.assertEqual(top_tasks[0].title, "Urgent Overdue")
        self.assertEqual(top_tasks[1].title, "High Today")
        self.assertEqual(top_tasks[2].title, "Medium Task")

        #  Low priority task should be excluded
        titles = [task.title for task in top_tasks]
        self.assertNotIn("Low Task", titles)

## What i have Learned 
Through this exercise, I learned that effective testing goes beyond simply checking if code runs—it’s about validating behavior with precision and intention. Writing unit tests for individual parts like due date calculations showed me the importance of isolating variables, controlling external factors like time, and using exact assertions to catch subtle bugs. Practicing TDD reinforced a disciplined workflow: starting with a failing test, implementing minimal code to pass it, and then refining both code and tests. I also saw how integration tests bring everything together, ensuring that separate functions collaborate correctly in real scenarios. Overall, I learned that good tests are clear, deterministic, and focused, and that they serve as both a safety net and a guide for writing better, more reliable code.
 