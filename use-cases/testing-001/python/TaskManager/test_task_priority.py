import unittest
from datetime import datetime, timedelta

from task_priority import calculate_task_score
from models import Task, TaskPriority, TaskStatus


class TestCalculateTaskScore(unittest.TestCase):
    def test_basic_score(self):
        """Test basic score calculation for MEDIUM priority task with no due date."""
        # Create a task with MEDIUM priority, no due date, IN_PROGRESS status, no tags, updated 2 days ago
        task = Task("Test Task", "Description", TaskPriority.MEDIUM, None, [])
        task.status = TaskStatus.IN_PROGRESS
        task.updated_at = datetime.now() - timedelta(days=2)
        
        score = calculate_task_score(task)
        
        # Expected: MEDIUM (2) * 10 = 20, no other bonuses/penalties
        self.assertEqual(score, 20)

    def test_assigned_to_current_user_gets_plus_12(self):
        """Task assigned to current_user should get +12 bonus."""
        task = Task("Assigned Task", "Description", TaskPriority.MEDIUM, None, [])
        task.status = TaskStatus.IN_PROGRESS
        task.updated_at = datetime.now() - timedelta(days=2)
        task.assigned_to = "current_user"

        score = calculate_task_score(task)

        self.assertEqual(score, 32)


if __name__ == '__main__':
    unittest.main()