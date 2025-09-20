# frontend_pms.py

import streamlit as st
import backend_pms as backend
import pandas as pd
from datetime import date

st.title("Web-based Performance Management System (PMS) 📊")

# --- User Session State Management ---
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'is_manager' not in st.session_state:
    st.session_state.is_manager = False
if 'login_status' not in st.session_state:
    st.session_state.login_status = "Logged Out"
    
# --- Login Section ---
st.sidebar.header("Login")
employees = backend.read_employees()
employee_names = {f"{e[1]} {e[2]}": e[0] for e in employees}
selected_employee_name = st.sidebar.selectbox("Select Employee", ["-"] + list(employee_names.keys()))

if selected_employee_name != "-":
    employee_id = employee_names[selected_employee_name]
    st.session_state.user_id = employee_id
    # Check if the selected employee is a manager (this would be handled by a proper login system)
    with backend.get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT is_manager FROM employees WHERE employee_id = %s;", (employee_id,))
            st.session_state.is_manager = cur.fetchone()[0]
    st.session_state.login_status = f"Logged in as {selected_employee_name}"

st.sidebar.write(st.session_state.login_status)

# --- Main Application Sections ---
menu_selection = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Goal & Task Setting", "Progress Tracking", "Feedback", "Reporting", "Business Insights"]
)

if menu_selection == "Dashboard":
    st.header("Personal Dashboard")
    if st.session_state.user_id:
        st.write(f"Welcome back, {selected_employee_name}! Here's a quick overview.")
        
        # Display user's goals
        st.subheader("My Goals")
        my_goals = backend.read_goals(employee_id=st.session_state.user_id)
        if my_goals:
            goals_df = pd.DataFrame(my_goals, columns=["Goal ID", "Description", "Due Date", "Status"])
            st.dataframe(goals_df)
        else:
            st.write("You have no goals assigned yet.")

elif menu_selection == "Goal & Task Setting":
    st.header("Goal & Task Setting")

    if st.session_state.is_manager:
        st.subheader("Set a New Goal for an Employee")
        employees_list = backend.read_employees(is_manager=False)
        emp_options = {f"{e[1]} {e[2]}": e[0] for e in employees_list}
        selected_emp_for_goal = st.selectbox("Select Employee", list(emp_options.keys()))

        if selected_emp_for_goal:
            goal_desc = st.text_area("Goal Description")
            due_date_goal = st.date_input("Due Date", date.today())
            if st.button("Set Goal"):
                backend.create_goal(goal_desc, due_date_goal, emp_options[selected_emp_for_goal], st.session_state.user_id)
                st.success("Goal set successfully!")
    else:
        st.subheader("My Goals & Tasks")
        my_goals_with_tasks = backend.read_goals(employee_id=st.session_state.user_id)
        if my_goals_with_tasks:
            for goal in my_goals_with_tasks:
                st.write(f"**Goal ID:** {goal[0]} - **Goal:** {goal[1]} (Status: {goal[3]})")
                st.write(f"**Due Date:** {goal[2]}")
                st.subheader("My Tasks for this Goal")
                tasks_for_goal = backend.read_tasks(goal_id=goal[0])
                if tasks_for_goal:
                    tasks_df = pd.DataFrame(tasks_for_goal, columns=["Task ID", "Description", "Status", "Approved"])
                    st.dataframe(tasks_df)
                else:
                    st.write("No tasks logged yet.")
                
                new_task_desc = st.text_input("Log a new task:", key=f"task_{goal[0]}")
                if st.button("Log Task", key=f"btn_task_{goal[0]}"):
                    backend.create_task(new_task_desc, goal[0])
                    st.success("Task logged for manager approval.")

elif menu_selection == "Progress Tracking":
    st.header("Progress Tracking")
    if st.session_state.is_manager:
        st.subheader("Review Goals and Approve Tasks")
        goals_to_review = backend.read_goals(manager_id=st.session_state.user_id)
        if goals_to_review:
            for goal in goals_to_review:
                st.write(f"**Goal ID:** {goal[0]} - **Description:** {goal[1]} (Status: {goal[3]})")
                new_status = st.selectbox("Update Status", ['Draft', 'In Progress', 'Completed', 'Cancelled'], key=f"goal_status_{goal[0]}")
                if st.button("Update Goal Status", key=f"btn_goal_status_{goal[0]}"):
                    backend.update_goal_status(goal[0], new_status)
                    st.success("Goal status updated.")
                
                st.subheader("Tasks for this Goal")
                tasks_to_approve = backend.read_tasks(goal_id=goal[0])
                if tasks_to_approve:
                    tasks_df = pd.DataFrame(tasks_to_approve, columns=["Task ID", "Description", "Status", "Approved"])
                    st.dataframe(tasks_df)
                    
                    st.write("---")
                    st.subheader("Approve a Task")
                    task_id_to_approve = st.selectbox("Select Task ID to Approve", [t[0] for t in tasks_to_approve], key=f"approve_{goal[0]}")
                    if st.button("Approve Selected Task", key=f"btn_approve_{goal[0]}"):
                        backend.update_task_approval(task_id_to_approve, True)
                        st.success(f"Task ID {task_id_to_approve} approved!")
                else:
                    st.write("No tasks to review.")
        else:
            st.write("No goals to review.")
    else:
        st.write("You are not a manager. This section is for managers to review progress.")

elif menu_selection == "Feedback":
    st.header("Feedback")
    if st.session_state.is_manager:
        st.subheader("Provide Feedback on a Goal")
        goals_for_feedback = backend.read_goals(manager_id=st.session_state.user_id)
        if goals_for_feedback:
            goal_options = {f"ID: {g[0]} - {g[1]}": g[0] for g in goals_for_feedback}
            selected_goal_for_feedback = st.selectbox("Select a Goal", list(goal_options.keys()))
            feedback_text = st.text_area("Your Feedback")
            if st.button("Submit Feedback"):
                backend.create_feedback(feedback_text, goal_options[selected_goal_for_feedback], st.session_state.user_id)
                st.success("Feedback submitted!")
        else:
            st.write("No goals to provide feedback on.")
    else:
        st.subheader("My Feedback History")
        my_goals_for_feedback = backend.read_goals(employee_id=st.session_state.user_id)
        if my_goals_for_feedback:
            for goal in my_goals_for_feedback:
                st.write(f"**Goal ID:** {goal[0]} - **Goal:** {goal[1]}")
                feedback_list = backend.read_feedback(goal[0])
                if feedback_list:
                    for fb in feedback_list:
                        st.info(f"Date: {fb[1]} - {fb[0]}")
                else:
                    st.write("No feedback yet.")
        else:
            st.write("You have no goals with feedback.")

elif menu_selection == "Reporting":
    st.header("Performance History & Reporting")
    st.subheader("All Goals and Feedback")
    all_goals_data = backend.read_goals()
    if all_goals_data:
        st.write("### All Goals")
        all_goals_df = pd.DataFrame(all_goals_data, columns=["Goal ID", "Description", "Due Date", "Status"])
        st.dataframe(all_goals_df)
        
        st.write("### Feedback History for Each Goal")
        for goal_id, goal_desc, _, _ in all_goals_data:
            feedback_list = backend.read_feedback(goal_id)
            if feedback_list:
                st.write(f"**Goal ID:** {goal_id} - **Goal:** {goal_desc}")
                for fb in feedback_list:
                    st.info(f"Date: {fb[1]} - {fb[0]}")
            
    else:
        st.write("No data available for reporting.")

elif menu_selection == "Business Insights":
    st.header("Business Insights Dashboard")
    insights = backend.get_insights()

    if insights:
        st.subheader("Employee Metrics")
        st.metric("Total Employees", insights["total_employees"])

        st.subheader("Goal Metrics")
        if insights["avg_due_date_years"] is not None:
            st.metric("Average Goal Duration (Years)", f"{insights['avg_due_date_years']:.2f}")
        else:
            st.write("No goals data for average duration.")
        
        if insights["min_due_date"] and insights["max_due_date"]:
            st.write(f"**Min Due Date:** {insights['min_due_date']}")
            st.write(f"**Max Due Date:** {insights['max_due_date']}")

        st.subheader("Goals by Status")
        if insights["goals_by_status"]:
            goals_status_df = pd.DataFrame(insights["goals_by_status"], columns=["Status", "Count"])
            st.bar_chart(goals_status_df.set_index("Status"))
        else:
            st.write("No goals data available.")