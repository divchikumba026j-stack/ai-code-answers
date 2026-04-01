## Exercise : Code Documentation:
## The Origin Code:Task Priority Sorting Algorithm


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
    # Calculate scores once and sort by the score
    task_scores = [(calculate_task_score(task), task) for task in tasks]
    sorted_tasks = [task for _, task in sorted(task_scores, reverse=True)]
    return sorted_tasks

def get_top_priority_tasks(tasks, limit=5):
    """Return the top N priority tasks."""
    sorted_tasks = sort_tasks_by_importance(tasks)
    return sorted_tasks[:limit]

  ## Prompt 1: Comprehensive Function Documentation
  def calculate_task_score(task):
    """
    Calculate a priority score for a task based on multiple weighted factors.

    The score is determined using:
    - Task priority level
    - Due date urgency
    - Task status
    - Special tags (e.g., blocker, critical)
    - Recency of last update

    Args:
        task (Task): A task object with the following attributes:
            - priority (TaskPriority): Priority level of the task
            - due_date (datetime, optional): Deadline of the task
            - status (TaskStatus): Current status of the task
            - tags (List[str]): List of tags associated with the task
            - updated_at (datetime): Last updated timestamp

    Returns:
        int: Calculated priority score. Higher scores indicate higher importance.

    Raises:
        AttributeError: If the task object is missing required attributes.
        TypeError: If task attributes are of incorrect types.

    Example:
        task = Task(priority=TaskPriority.HIGH, due_date=datetime.now(), ...)
        score = calculate_task_score(task)

    Notes:
        - Overdue tasks receive a significant score boost.
        - Completed tasks are heavily penalized.
        - Recently updated tasks are slightly prioritized.
        - Missing priority defaults to score 0.
    """

## Review Accuracy and Completeness:
   What is correct
    -All parameters are clearly defined
    -Return types are included
    -Logic explanation is accurate
    -Examples are simple and correct
    -Notes explain behavior well

## What improvements were identified?
  -Add explicit mention of:
  -Missing attributes handling
  -Negative scores
  -Default values (e.g., unknown priority → 0)
  -Improve clarity on real-world edge cases
  -Align documented exceptions with actual code behavior


## How did adjusting the prompt help

 Adjusting the prompt:

 -Forced more detailed explanations
 -Improved handling of edge cases
 -Made documentation more developer-friendly and realistic
 -Reduced ambiguity in assumptions

## what i learnt using prompt 2
 -Prompt 2 helped me understand not just what the code does, but why it was designed that way. I was able to break down the logic, identify assumptions, and spot areas for improvement such as handling edge cases and optimizing performance.

## A Final Documentation 

def calculate_task_score(task):
    """
    Compute a dynamic priority score for a task based on urgency, importance,
    and recent activity.

    High-Level Intent:
        This function assigns a numerical score to a task so that tasks can be
        ranked and prioritized effectively. It combines multiple real-world
        factors such as deadlines, priority levels, and task status.

    How It Works:
        1. Assigns a base score from the task's priority level.
        2. Increases score based on how قريب the due date is:
            - Overdue tasks receive the highest boost.
            - Tasks due today or soon receive moderate boosts.
        3. Reduces score for completed or review-stage tasks.
        4. Boosts tasks tagged as critical (e.g., "blocker", "urgent").
        5. Slightly increases score for recently updated tasks.

    Args:
        task (Task): A task object with attributes:
            - priority (TaskPriority)
            - due_date (datetime, optional)
            - status (TaskStatus)
            - tags (List[str])
            - updated_at (datetime)

    Returns:
        int: A computed score where higher values indicate higher importance.

    Raises:
        AttributeError: If required attributes are missing.
        TypeError: If attributes are not of expected types.

    Assumptions:
        - task has all required attributes
        - task.tags is iterable
        - datetime fields are valid

    Edge Cases:
        - Tasks without due_date skip urgency scoring.
        - Unknown priority defaults to 0.
        - Completed tasks may result in negative scores.
        - Missing updated_at will cause failure.

    Example:
        >>> score = calculate_task_score(task)

    Notes:
        - Scoring uses fixed weights (magic numbers).
        - Overdue tasks are heavily prioritized.
        - Recently updated tasks get a small boost.
    """


    def sort_tasks_by_importance(tasks):
    """
    Sort a list of tasks in descending order based on their calculated importance.

    High-Level Intent:
        To rank tasks so that the most urgent and important ones appear first,
        enabling efficient task management and decision-making.

    How It Works:
        1. Calculates a score for each task using calculate_task_score().
        2. Stores (score, task) pairs.
        3. Sorts pairs in descending order of score.
        4. Extracts and returns sorted tasks.

    Args:
        tasks (List[Task]): A list of task objects.

    Returns:
        List[Task]: Tasks sorted from highest to lowest importance.

    Raises:
        TypeError: If tasks is not iterable.

    Assumptions:
        - tasks is a list or iterable of valid task objects

    Edge Cases:
        - Empty list returns empty list.
        - Tasks with equal scores maintain relative order (stable sort).

    Example:
        >>> sorted_tasks = sort_tasks_by_importance(task_list)

    Notes:
        - Scoring is recalculated each time (no caching).
        - Performance depends on number of tasks.
    """


 ## Which parts of the documentation were most challenging for the AI?

The most challenging parts were:

-Identifying edge cases
-The AI did not fully capture situations like missing attributes, negative scores, or unusual inputs unless explicitly told to.
-Understanding implicit assumptions
-For example, the code assumes that the task object always has attributes like priority, tags, and updated_at, but this was not initially highlighted.
-Aligning exceptions with actual code behavior
-The AI mentioned possible errors like AttributeError, but the code itself does not explicitly handle them.

-So, the AI was good at structure, but weaker at deep reasoning about real-world usage and risks.

## What additional information did you need to provide in your prompts?

To improve the results, I had to include:

-A request to explicitly describe edge cases
-Instructions to include assumptions about input data
-A requirement to explain default behaviors (e.g., unknown priority = 0)
-A focus on real-world scenarios and potential failures

-Adding these made the documentation more complete and practical, not just theoretical.

## How would you use this approach in your own projects?

I would use this approach in three main ways:

-Documenting my code automatically
-Use Prompt 1 to quickly generate structured docstrings for functions.
-Understanding complex code faster
-Use Prompt 2 to break down logic, especially when working with unfamiliar codebases.
-Improving code quality
-Combine both prompts to identify:
-Edge cases
-Weak design decisions
-Possible improvement  

## Exercise : API Documentation:

## Options: Document a Python /Flask API Example.

## User Registration Endpoint:

@app.route('/api/users/register', methods=['POST'])
def register_user():
    """Register a new user"""
    data = request.get_json()

    # Validate required fields
    required_fields = ['username', 'email', 'password']
    for field in required_fields:
        if field not in data:
            return jsonify({
                'error': 'Missing required field',
                'message': f'{field} is required'
            }), 400

    # Check if username or email already exists
    if User.query.filter_by(username=data['username']).first():
        return jsonify({
            'error': 'Username taken',
            'message': 'Username is already in use'
        }), 409

    if User.query.filter_by(email=data['email']).first():
        return jsonify({
            'error': 'Email exists',
            'message': 'An account with this email already exists'
        }), 409

    # Validate email format
    if not re.match(r"^[^@]+@[^@]+\.[^@]+$", data['email']):
        return jsonify({
            'error': 'Invalid email',
            'message': 'Please provide a valid email address'
        }), 400

    # Validate password strength
    if len(data['password']) < 8:
        return jsonify({
            'error': 'Weak password',
            'message': 'Password must be at least 8 characters long'
        }), 400

    # Create new user
    try:
        # Hash password
        password_hash = generate_password_hash(data['password'])

        # Create user object
        new_user = User(
            username=data['username'],
            email=data['email'].lower(),
            password_hash=password_hash,
            created_at=datetime.utcnow(),
            role='user'
        )

        # Add user to database
        db.session.add(new_user)
        db.session.commit()

        # Generate confirmation token
        confirmation_token = generate_confirmation_token(new_user.id)

        # Send confirmation email
        try:
            send_confirmation_email(new_user.email, confirmation_token)
        except Exception as e:
            # Log email error but continue
            app.logger.error(f"Failed to send confirmation email: {str(e)}")

        # Create response without password
        user_data = {
            'id': new_user.id,
            'username': new_user.username,
            'email': new_user.email,
            'created_at': new_user.created_at.isoformat(),
            'role': new_user.role
        }

        return jsonify({
            'message': 'User registered successfully',
            'user': user_data
        }), 201

    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Error registering user: {str(e)}")
        return jsonify({
            'error': 'Server error',
            'message': 'Failed to register user'
        }), 500


## Comprehensive Endpoint Documentation:

## 1. Purpose

This endpoint is used to register a new user account in the system.

It performs the following operations:

-Validates incoming user data
-Ensures required fields are provided
-Checks for duplicate username and email
-Validates email format and password strength
-Hashes the password securely
-Stores the user in the database
-Generates a confirmation token
-Attempts to send a confirmation email
-Returns the created user (excluding sensitive information)

## Body Parameters:


| Field    | Type   | Required | Description                          |
| -------- | ------ | -------- | ------------------------------------ |
| username | string | Yes      | Unique username for the user         |
| email    | string | Yes      | Valid email address                  |
| password | string | Yes      | User password (minimum 8 characters) |

## User Object Fields:
 
 | Field      | Type                  | Description                 |
| ---------- | --------------------- | --------------------------- |
| id         | integer               | Unique user ID              |
| username   | string                | Registered username         |
| email      | string                | User email (lowercased)     |
| created_at | string (ISO datetime) | Account creation timestamp  |
| role       | string                | User role (default: "user") |

## Missing Required Field:
{
  "error": "Missing required field",
  "message": "email is required"
}

## The Converted Documentation using prompt 2

openapi: 3.0.3
info:
  title: User Registration API
  description: API for registering new users with validation, duplicate checks, and email confirmation.
  version: 1.0.0

servers:
  - url: http://localhost:5000
    description: Local development server

paths:
  /api/users/register:
    post:
      summary: Register a new user
      description: |
        Creates a new user account after validating input data, checking for duplicates,
        hashing the password, storing the user in the database, and sending a confirmation email.
      tags:
        - Users
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required:
                - username
                - email
                - password
              properties:
                username:
                  type: string
                  description: Unique username for the user
                  example: john_doe
                email:
                  type: string
                  description: Valid email address
                  example: john@example.com
                password:
                  type: string
                  description: Password with minimum 8 characters
                  example: securepassword123
      responses:
        "201":
          description: User registered successfully
          content:
            application/json:
              schema:
                type: object
                properties:
                  message:
                    type: string
                  user:
                    type: object
                    properties:
                      id:
                        type: integer
                      username:
                        type: string
                      email:
                        type: string
                      created_at:
                        type: string
                        format: date-time
                      role:
                        type: string
              example:
                message: User registered successfully
                user:
                  id: 1
                  username: john_doe
                  email: john@example.com
                  created_at: 2026-03-25T12:00:00
                  role: user

        "400":
          description: Validation error
          content:
            application/json:
              schema:
                type: object
                properties:
                  error:
                    type: string
                  message:
                    type: string
              examples:
                missing_field:
                  summary: Missing required field
                  value:
                    error: Missing required field
                    message: email is required
                invalid_email:
                  summary: Invalid email format
                  value:
                    error: Invalid email
                    message: Please provide a valid email address
                weak_password:
                  summary: Weak password
                  value:
                    error: Weak password
                    message: Password must be at least 8 characters long

        "409":
          description: Conflict error (duplicate username or email)
          content:
            application/json:
              schema:
                type: object
                properties:
                  error:
                    type: string
                  message:
                    type: string
              examples:
                username_taken:
                  value:
                    error: Username taken
                    message: Username is already in use
                email_exists:
                  value:
                    error: Email exists
                    message: An account with this email already exists

        "500":
          description: Server error
          content:
            application/json:
              schema:
                type: object
                properties:
                  error:
                    type: string
                  message:
                    type: string
              example:
                error: Server error
                message: Failed to register user

## The Developer Usage Guide:
## The Prompt:
Please create a developer guide for using this API endpoint. The guide should explain how to:

1. Authenticate with the API
2. Properly format requests
3. Handle and interpret responses
4. Deal with common errors
5. Include example code in Python for making requests

API information:

Endpoint: POST /api/users/register

Description:
This endpoint registers a new user by validating input data, checking for duplicate usernames and emails, enforcing password and email rules, hashing the password, storing the user in the database, and sending a confirmation email.

Request:
Content-Type: application/json

Body:
{
  "username": "string",
  "email": "string",
  "password": "string (min 8 characters)"
}

Responses:
201 - User created successfully
400 - Validation error (missing fields, invalid email, weak password)
409 - Username or email already exists
500 - Server error

Target audience:
Beginner to intermediate developers who are learning to work with REST APIs.

Tone:
Friendly and practical

## Developer Guide:
-Who This Is For

This guide is for beginner to intermediate developers who want to integrate user registration into their applications using a REST API.

## Authentication
-No authentication is required
-This is a public endpoint
-You do NOT need:
-API keys
-Tokens
-Authorization headers

## You can call this endpoint directly

## How to Format Requests
## Required Header

## Request Body

You must send a JSON object with:

username → string
email → valid email format
password → minimum 8 characters

## Example Request
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "securepassword123"
}
## Handling & Interpreting Responses

{
  "message": "User registered successfully",
  "user": {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "created_at": "2026-03-25T12:00:00",
    "role": "user"
  }
}
## What it means:
User was created successfully
Password is NOT returned (for security)

## Dealing with Common Errors
## Bad Request

Happens when:

-Missing fields
-Invalid email
-Password too short

Example:

{
  "error": "Invalid email",
  "message": "Please provide a valid email address"
}

## Conflict

Happens when:

-Username already exists
-Email already exists

Example:

{
  "error": "Username taken",
  "message": "Username is already in use"
}

## Sharing wat i have learnt:
## parts that were most challenging:
-Edge cases (e.g., missing JSON, email failure not blocking flow)
-Implicit assumptions (like required fields always existing)
-Internal processes (token generation and email sending not fully visible)

## How did you adjust your prompts to get better results?
-Asked explicitly for edge cases and assumptions
-Included error handling and real-world scenarios
-Specified clear structure and format (docstrings, OpenAPI, guide)

## Which documentation format was most effective?
Developer guide format was most effective
- because it is:
-Easy to understand
-Practical for real use
-Focused on how to actually use the API

## How would you use this approach in your workflow?
-Use AI to generate initial documentation
-Refine prompts to improve accuracy and completeness
-Combine formats (docstrings + guide + OpenAPI)
-Use it to review, understand, and improve APIs