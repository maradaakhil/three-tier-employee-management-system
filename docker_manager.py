import subprocess

def run_command(command):
    subprocess.run(command, check=True)
def remove_container(name):
    subprocess.run(
        ["docker", "rm", "-f", name],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
print("Cleaning up old containers...")

remove_container("employee-frontend")
remove_container("employee-backend")
remove_container("employee-database")

# 1. Create MySQL container
print("Starting MySQL database...")

run_command([
    "docker", "run", "-d",
    "--name", "employee-database",
    "-e", "MYSQL_ROOT_PASSWORD=RootPassword123",
    "-e", "MYSQL_DATABASE=employeedb",
    "-e", "MYSQL_USER=employeeuser",
    "-e", "MYSQL_PASSWORD=EmployeePassword123",
    "-v", "employee_data:/var/lib/mysql",
    "mysql:8.4"
])


# 2. Create backend image
print("Building FastAPI backend...")

run_command([
    "docker", "build",
    "-t", "employee-backend",
    "./backend"
])


# 3. Start backend container
print("Starting backend...")

run_command([
    "docker", "run", "-d",
    "--name", "employee-backend",
    "--network", "employee-network",
    "-e", "DB_HOST=employee-database",
    "-e", "DB_USER=employeeuser",
    "-e", "DB_PASSWORD=EmployeePassword123",
    "-e", "DB_NAME=employeedb",
    "-p", "5000:5000",
    "employee-backend"
])


# 4. Build frontend image
print("Building frontend...")

run_command([
    "docker", "build",
    "-t", "employee-frontend",
    "./frontend"
])


# 5. Start frontend container
print("Starting frontend...")

run_command([
    "docker", "run", "-d",
    "--name", "employee-frontend",
    "-p", "8501:8501",
    "-e", "BACKEND_URL=http://employee-backend:5000",
    "--link", "employee-backend:backend",
    "employee-frontend"
])

print("Employee Management System started!")
