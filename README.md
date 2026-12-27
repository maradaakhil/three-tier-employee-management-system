# Three-Tier Employee Management System

## Project Overview

A Python-based Employee Management System built using **three-tier architecture**. The application uses Docker to containerize the frontend, backend and database.

## Architecture

1. **Presentation Layer – Streamlit:** User interface for entering and viewing employee details.
2. **Application Layer – Python:** Processes requests and handles employee operations.
3. **Database Layer – MySQL:** Stores employee information.

## Technologies Used

- Python
- Streamlit
- MySQL 8.4
- Docker
- Ubuntu Linux
- Git and GitHub

## Project Structure

```text
employee-management-system/
├── docker_manager.py
├── backend/
│   ├── Dockerfile
│   ├── app.py
│   └── requirements.txt
├── frontend/
│   ├── Dockerfile
│   ├── app.py
│   └── requirements.txt
└── README.md
```

## Features

- Employee information management.
- Frontend and backend integration.
- MySQL database connectivity.
- Docker containerization.
- Docker networking and persistent storage.

## Run the Project

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/three-tier-employee-management-system.git
cd three-tier-employee-management-system
```

Start the application:

```bash
python3 docker_manager.py
```

Open in your browser:

```text
http://localhost:8501
```

## Learning Outcomes

- Three-tier architecture.
- Docker images and containers.
- Docker networking and volumes.
- Python and MySQL integration.
- Linux and Git commands.

## Future Enhancements

- Admin and employee authentication.
- Role-based access control.
- Automated database backups.
- CI/CD integration.

## Author

**Akhil**
