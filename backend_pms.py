# backend_pms.py

import psycopg2
import os
from contextlib import contextmanager
from datetime import date

# Database connection details from environment variables
DB_NAME = os.environ.get('POSTGRES_DB', 'PMS')
DB_USER = os.environ.get('POSTGRES_USER', 'postgres')
DB_PASSWORD = os.environ.get('POSTGRES_PASSWORD', 'Keerthi')
DB_HOST = os.environ.get('POSTGRES_HOST', 'localhost')

@contextmanager
def get_db_connection():
    """Provides a managed database connection."""
    conn = psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST
    )
    try:
        yield conn
    finally:
        conn.close()

# --- Employee CRUD Operations ---

def create_employee(first_name, last_name, position, is_manager):
    """Adds a new employee to the database."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO employees (first_name, last_name, position, is_manager) VALUES (%s, %s, %s, %s) RETURNING employee_id;",
                (first_name, last_name, position, is_manager)
            )
            employee_id = cur.fetchone()[0]
            conn.commit()
            return employee_id

def read_employees(is_manager=None):
    """Retrieves a list of all employees."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            if is_manager is not None:
                cur.execute("SELECT employee_id, first_name, last_name FROM employees WHERE is_manager = %s;", (is_manager,))
            else:
                cur.execute("SELECT employee_id, first_name, last_name FROM employees;")
            return cur.fetchall()

def update_employee(employee_id, first_name, last_name, position):
    """Updates an existing employee's details."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE employees SET first_name = %s, last_name = %s, position = %s WHERE employee_id = %s;",
                (first_name, last_name, position, employee_id)
            )
            conn.commit()

def delete_employee(employee_id):
    """Deletes an employee from the database."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM employees WHERE employee_id = %s;", (employee_id,))
            conn.commit()

# --- Goal CRUD Operations ---

def create_goal(description, due_date, employee_id, manager_id):
    """Creates a new goal."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO goals (goal_description, due_date, employee_id, manager_id) VALUES (%s, %s, %s, %s);",
                (description, due_date, employee_id, manager_id)
            )
            conn.commit()

def read_goals(employee_id=None, manager_id=None):
    """Reads goals for a specific employee or managed by a specific manager."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            if employee_id:
                cur.execute("SELECT goal_id, goal_description, due_date, status FROM goals WHERE employee_id = %s;", (employee_id,))
            elif manager_id:
                cur.execute("SELECT goal_id, goal_description, due_date, status FROM goals WHERE manager_id = %s;", (manager_id,))
            else:
                cur.execute("SELECT goal_id, goal_description, due_date, status FROM goals;")
            return cur.fetchall()

def update_goal_status(goal_id, status):
    """Updates the status of a specific goal."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE goals SET status = %s WHERE goal_id = %s;", (status, goal_id))
            conn.commit()

def delete_goal(goal_id):
    """Deletes a goal."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM goals WHERE goal_id = %s;", (goal_id,))
            conn.commit()

# --- Task CRUD Operations ---

def create_task(description, goal_id):
    """Creates a new task for a goal."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO tasks (task_description, goal_id) VALUES (%s, %s);",
                (description, goal_id)
            )
            conn.commit()

def read_tasks(goal_id=None):
    """Reads tasks for a specific goal."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            if goal_id:
                cur.execute("SELECT task_id, task_description, status, is_approved FROM tasks WHERE goal_id = %s;", (goal_id,))
            else:
                cur.execute("SELECT task_id, task_description, status, is_approved FROM tasks;")
            return cur.fetchall()

def update_task_approval(task_id, is_approved):
    """Updates the approval status of a task."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE tasks SET is_approved = %s WHERE task_id = %s;", (is_approved, task_id))
            conn.commit()

def delete_task(task_id):
    """Deletes a task."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM tasks WHERE task_id = %s;", (task_id,))
            conn.commit()

# --- Feedback CRUD Operations ---

def create_feedback(feedback_text, goal_id, manager_id):
    """Creates new feedback for a goal."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO feedback (feedback_text, goal_id, manager_id) VALUES (%s, %s, %s);",
                (feedback_text, goal_id, manager_id)
            )
            conn.commit()

def read_feedback(goal_id):
    """Reads all feedback for a given goal."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT feedback_text, feedback_date FROM feedback WHERE goal_id = %s;", (goal_id,))
            return cur.fetchall()

# --- Business Insights Operations ---

def get_insights():
    """Provides business insights using aggregate functions."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            # Insights using COUNT, SUM, AVG, MIN, MAX
            cur.execute("SELECT COUNT(*) FROM employees;")
            total_employees = cur.fetchone()[0]

            cur.execute("SELECT AVG(EXTRACT(YEAR FROM AGE(due_date, CURRENT_DATE))) FROM goals;")
            avg_due_date_years = cur.fetchone()[0]

            cur.execute("SELECT MIN(due_date), MAX(due_date) FROM goals;")
            min_due_date, max_due_date = cur.fetchone()
            
            cur.execute("SELECT status, COUNT(*) FROM goals GROUP BY status;")
            goals_by_status = cur.fetchall()
            
            return {
                "total_employees": total_employees,
                "avg_due_date_years": avg_due_date_years,
                "min_due_date": min_due_date,
                "max_due_date": max_due_date,
                "goals_by_status": goals_by_status
            }