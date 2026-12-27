from flask import Flask, request, jsonify
import mysql.connector
import os
import time

app = Flask(__name__)


# Database connection
def get_connection():

    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "db"),
        user=os.getenv("DB_USER", "employeeuser"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME", "employeedb")
    )


# Initialize database table
def initialize_database():

    for attempt in range(20):

        try:

            connection = get_connection()

            cursor = connection.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS employees (

                    id INT AUTO_INCREMENT PRIMARY KEY,

                    name VARCHAR(100) NOT NULL,

                    age INT NOT NULL,

                    gender VARCHAR(20) NOT NULL,

                    department VARCHAR(100) NOT NULL,

                    position VARCHAR(100) NOT NULL,

                    email VARCHAR(150) NOT NULL UNIQUE,

                    salary DECIMAL(12,2) NOT NULL

                )
            """)

            connection.commit()

            cursor.close()

            connection.close()

            print("Employee database initialized")

            return

        except mysql.connector.Error as error:

            print("Waiting for MySQL:", error)

            time.sleep(3)

    raise RuntimeError("Could not connect to MySQL")


# Validate employee information
def validate_employee(data):

    required_fields = [
        "name",
        "age",
        "gender",
        "department",
        "position",
        "email",
        "salary"
    ]

    for field in required_fields:

        if field not in data or data[field] is None:
            return f"{field} is required"

    if not isinstance(data["name"], str) or not data["name"].strip():
        return "Valid name is required"

    if not isinstance(data["age"], int) or isinstance(data["age"], bool):
        return "Age must be an integer"

    if not 18 <= data["age"] <= 100:
        return "Age must be between 18 and 100"

    if data["gender"] not in ["Male", "Female", "Other"]:
        return "Invalid gender"

    for field in ["department", "position", "email"]:
        if not isinstance(data[field], str) or not data[field].strip():
            return f"Valid {field} is required"

    if "@" not in data["email"]:
        return "Invalid email address"

    try:

        salary = float(data["salary"])

        if salary < 0:
            return "Salary cannot be negative"

    except (ValueError, TypeError):
        return "Salary must be numeric"

    return None


# Health check API
@app.route("/api/health", methods=["GET"])
def health():

    return jsonify({
        "status": "healthy",
        "service": "employee-backend"
    })


# Retrieve all employees
@app.route("/api/employees", methods=["GET"])
def get_employees():

    connection = get_connection()

    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT * FROM employees ORDER BY id")

    employees = cursor.fetchall()

    cursor.close()

    connection.close()

    for employee in employees:
        employee["salary"] = float(employee["salary"])

    return jsonify(employees)


# Add employee
@app.route("/api/employees", methods=["POST"])
def add_employee():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "JSON object required"}), 400

    error = validate_employee(data)

    if error:
        return jsonify({"error": error}), 400

    connection = get_connection()

    cursor = connection.cursor()

    try:

        cursor.execute("""
            INSERT INTO employees
            (name, age, gender, department, position, email, salary)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            data["name"].strip(),
            data["age"],
            data["gender"],
            data["department"].strip(),
            data["position"].strip(),
            data["email"].strip().lower(),
            float(data["salary"])
        ))

        connection.commit()

        return jsonify({
            "message": "Employee added successfully",
            "employee_id": cursor.lastrowid
        }), 201

    except mysql.connector.IntegrityError:

        return jsonify({
            "error": "An employee with this email already exists"
        }), 409

    finally:

        cursor.close()

        connection.close()


# Update employee
@app.route("/api/employees/<int:employee_id>", methods=["PUT"])
def update_employee(employee_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "JSON object required"}), 400

    error = validate_employee(data)

    if error:
        return jsonify({"error": error}), 400

    connection = get_connection()

    cursor = connection.cursor()

    try:

        cursor.execute("""
            UPDATE employees

            SET name=%s,
                age=%s,
                gender=%s,
                department=%s,
                position=%s,
                email=%s,
                salary=%s

            WHERE id=%s
        """, (
            data["name"].strip(),
            data["age"],
            data["gender"],
            data["department"].strip(),
            data["position"].strip(),
            data["email"].strip().lower(),
            float(data["salary"]),
            employee_id
        ))

        connection.commit()

        if cursor.rowcount == 0:

            return jsonify({
                "error": "Employee not found or no changes made"
            }), 404

        return jsonify({
            "message": "Employee updated successfully"
        })

    except mysql.connector.IntegrityError:

        return jsonify({
            "error": "Email address already belongs to another employee"
        }), 409

    finally:

        cursor.close()

        connection.close()


# Delete employee
@app.route("/api/employees/<int:employee_id>", methods=["DELETE"])
def delete_employee(employee_id):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM employees WHERE id=%s",
        (employee_id,)
    )

    connection.commit()

    deleted = cursor.rowcount

    cursor.close()

    connection.close()

    if deleted == 0:

        return jsonify({
            "error": "Employee not found"
        }), 404

    return jsonify({
        "message": "Employee deleted successfully"
    })


if __name__ == "__main__":

    initialize_database()

    app.run(
        host="0.0.0.0",
        port=5000
    )
