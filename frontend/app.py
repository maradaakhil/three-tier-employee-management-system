import streamlit as st
import requests
import pandas as pd
import os


# Application configuration
st.set_page_config(
    page_title="Employee Management System",
    page_icon="🏢",
    layout="wide"
)


# Backend URL
API_URL = os.getenv(
    "BACKEND_URL",
    "http://backend:5000"
)


# API communication function
def api_request(method, endpoint, data=None):

    try:

        response = requests.request(
            method,
            f"{API_URL}{endpoint}",
            json=data,
            timeout=10
        )

        try:
            result = response.json()
        except ValueError:
            result = {"error": "Invalid response from backend"}

        return response.status_code, result

    except requests.RequestException as error:

        return 503, {
            "error": f"Backend connection failed: {error}"
        }


# Retrieve employee information
def fetch_employees():

    status, result = api_request(
        "GET",
        "/api/employees"
    )

    if status == 200:
        return result

    st.error(result.get("error", "Unable to retrieve employees"))

    return []


# Dashboard title
st.title("🏢 Employee Management System")

st.caption("Manage employee information using a three-tier application")


# Sidebar navigation
st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select an option",
    [
        "Dashboard",
        "Add Employee",
        "View Employees",
        "Update Employee",
        "Delete Employee"
    ]
)


# Dashboard
if page == "Dashboard":

    st.header("Employee Dashboard")

    employees = fetch_employees()

    total_employees = len(employees)

    total_salary = sum(
        float(employee["salary"])
        for employee in employees
    )

    departments = len(set(
        employee["department"]
        for employee in employees
    ))

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Employees",
        total_employees
    )

    col2.metric(
        "Departments",
        departments
    )

    col3.metric(
        "Total Annual Salary",
        f"₹{total_salary:,.2f}"
    )

    st.subheader("Department-wise Employee Count")

    if employees:

        df = pd.DataFrame(employees)

        department_counts = df["department"].value_counts()

        st.bar_chart(department_counts)

        st.subheader("Recent Employee Records")

        st.dataframe(
            df,
            use_container_width=True
        )

    else:

        st.info("No employee records available yet.")


# Add employee
elif page == "Add Employee":

    st.header("Add New Employee")

    with st.form("add_employee_form"):

        name = st.text_input("Employee Name")

        col1, col2 = st.columns(2)

        with col1:

            age = st.number_input(
                "Age",
                min_value=18,
                max_value=100,
                value=23
            )

            gender = st.selectbox(
                "Gender",
                ["Male", "Female", "Other"]
            )

            department = st.selectbox(
                "Department",
                [
                    "Engineering",
                    "Human Resources",
                    "Finance",
                    "Marketing",
                    "Sales",
                    "Operations",
                    "IT"
                ]
            )

        with col2:

            position = st.selectbox(
                "Position",
                [
                    "Software Engineer",
                    "DevOps Engineer",
                    "Data Analyst",
                    "AI Engineer",
                    "Project Manager",
                    "HR Executive",
                    "Accountant",
                    "Business Analyst",
                    "Team Lead",
                    "Other"
                ]
            )

            email = st.text_input("Email Address")

            salary = st.number_input(
                "Annual Salary (INR)",
                min_value=0.0,
                value=300000.0,
                step=10000.0
            )

        submitted = st.form_submit_button(
            "Add Employee",
            use_container_width=True
        )

        if submitted:

            employee = {
                "name": name,
                "age": int(age),
                "gender": gender,
                "department": department,
                "position": position,
                "email": email,
                "salary": salary
            }

            status, result = api_request(
                "POST",
                "/api/employees",
                employee
            )

            if status == 201:

                st.success(
                    f"Employee added! Employee ID: {result['employee_id']}"
                )

            else:

                st.error(
                    result.get("error", "Unable to add employee")
                )


# View employees
elif page == "View Employees":

    st.header("Employee Records")

    if st.button("Refresh Records"):

        st.rerun()

    employees = fetch_employees()

    if employees:

        df = pd.DataFrame(employees)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No employees found.")


# Update employee
elif page == "Update Employee":

    st.header("Update Employee Details")

    employees = fetch_employees()

    if employees:

        employee_ids = [
            employee["id"]
            for employee in employees
        ]

        selected_id = st.selectbox(
            "Select Employee ID",
            employee_ids
        )

        employee = next(
            employee for employee in employees
            if employee["id"] == selected_id
        )

        with st.form("update_employee_form"):

            name = st.text_input(
                "Employee Name",
                value=employee["name"]
            )

            age = st.number_input(
                "Age",
                min_value=18,
                max_value=100,
                value=int(employee["age"])
            )

            gender = st.selectbox(
                "Gender",
                ["Male", "Female", "Other"],
                index=["Male", "Female", "Other"].index(
                    employee["gender"]
                )
            )

            departments = [
                "Engineering",
                "Human Resources",
                "Finance",
                "Marketing",
                "Sales",
                "Operations",
                "IT"
            ]

            department = st.selectbox(
                "Department",
                departments,
                index=departments.index(employee["department"])
                if employee["department"] in departments else 0
            )

            position = st.text_input(
                "Position",
                value=employee["position"]
            )

            email = st.text_input(
                "Email",
                value=employee["email"]
            )

            salary = st.number_input(
                "Annual Salary",
                min_value=0.0,
                value=float(employee["salary"]),
                step=10000.0
            )

            submitted = st.form_submit_button(
                "Update Employee"
            )

            if submitted:

                updated_employee = {
                    "name": name,
                    "age": int(age),
                    "gender": gender,
                    "department": department,
                    "position": position,
                    "email": email,
                    "salary": salary
                }

                status, result = api_request(
                    "PUT",
                    f"/api/employees/{selected_id}",
                    updated_employee
                )

                if status == 200:

                    st.success("Employee updated successfully!")

                else:

                    st.error(
                        result.get("error", "Update failed")
                    )

    else:

        st.info("No employees available to update.")


# Delete employee
elif page == "Delete Employee":

    st.header("Delete Employee")

    employees = fetch_employees()

    if employees:

        employee_options = {
            f"{employee['id']} - {employee['name']}": employee["id"]
            for employee in employees
        }

        selected_employee = st.selectbox(
            "Select employee",
            list(employee_options.keys())
        )

        selected_id = employee_options[selected_employee]

        if st.button("Delete Employee", type="primary"):

            status, result = api_request(
                "DELETE",
                f"/api/employees/{selected_id}"
            )

            if status == 200:

                st.success("Employee deleted successfully!")

            else:

                st.error(
                    result.get("error", "Delete failed")
                )

    else:

        st.info("No employees available to delete.")
