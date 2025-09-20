
CREATE TABLE employees (
    employee_id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    position VARCHAR(50),
    is_manager BOOLEAN DEFAULT FALSE
);

CREATE TABLE goals (
    goal_id SERIAL PRIMARY KEY,
    goal_description TEXT NOT NULL,
    due_date DATE NOT NULL,
    status VARCHAR(20) DEFAULT 'Draft',
    employee_id INTEGER REFERENCES employees(employee_id) ON DELETE CASCADE,
    manager_id INTEGER REFERENCES employees(employee_id) ON DELETE SET NULL
);

CREATE TABLE tasks (
    task_id SERIAL PRIMARY KEY,
    task_description TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'Pending',
    goal_id INTEGER REFERENCES goals(goal_id) ON DELETE CASCADE,
    is_approved BOOLEAN DEFAULT FALSE
);

CREATE TABLE feedback (
    feedback_id SERIAL PRIMARY KEY,
    feedback_text TEXT NOT NULL,
    feedback_date DATE DEFAULT CURRENT_DATE,
    goal_id INTEGER REFERENCES goals(goal_id) ON DELETE CASCADE,
    manager_id INTEGER REFERENCES employees(employee_id) ON DELETE SET NULL
);

CREATE OR REPLACE FUNCTION automated_feedback_on_goal_status()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.status = 'Completed' THEN
        INSERT INTO feedback (feedback_text, goal_id, manager_id)
        VALUES ('Goal marked as completed.', NEW.goal_id, NEW.manager_id);
    ELSIF NEW.status = 'Cancelled' THEN
        INSERT INTO feedback (feedback_text, goal_id, manager_id)
        VALUES ('Goal has been cancelled.', NEW.goal_id, NEW.manager_id);
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_automated_feedback
AFTER UPDATE OF status ON goals
FOR EACH ROW
WHEN (NEW.status = 'Completed' OR NEW.status = 'Cancelled')
EXECUTE FUNCTION automated_feedback_on_goal_status();

INSERT INTO employees (first_name, last_name, is_manager) VALUES ('John', 'Doe', TRUE), ('Jane', 'Smith', FALSE), ('Peter', 'Jones', FALSE);
INSERT INTO goals (goal_description, due_date, employee_id, manager_id) VALUES ('Complete project Alpha', '2025-12-31', 2, 1);