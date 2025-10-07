# MCP Instance Server

This project is a FastAPI-based server designed to act as a secure backend for a Multi-Conditional Prompt (MCP) system. It exposes endpoints to check the status of an MCP instance and to execute predefined tools, with all sensitive endpoints protected by JSON Web Tokens (JWT).

This server is intended to be called by another service (e.g., a primary AI orchestrator) that generates the JWTs and requests tool executions.

## Features

-   **FastAPI Backend**: A modern, high-performance Python web framework.
-   **JWT Authentication**: Secure endpoints using JWTs passed in the `Authorization` header.
-   **Tool Execution**: An endpoint to dynamically execute registered "tools" (simulated functions).
-   **Status Endpoint**: A protected endpoint to get the current status of an MCP instance.
-   **Vercel Ready**: Includes a `vercel.json` for easy deployment to Vercel.

## Local Setup and Testing

Follow these instructions to run and test the server on your local machine.

### Prerequisites

-   Python 3.8+
-   `pip` (Python package installer)

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd mcp-instance-server
```

### 2. Create a Virtual Environment

It's highly recommended to use a virtual environment to manage project dependencies.

```bash
# For macOS/Linux
python3 -m venv venv
source venv/bin/activate

# For Windows
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

Install the required Python packages from `requirements.txt`.

```bash
pip install -r requirements.txt
```

### 4. Set Environment Variable

The server requires a `JWT_SECRET` to decode and verify tokens. You must set this as an environment variable in your terminal session.

**Important**: The secret key must be the *exact same* key used by the client/service that generates the JWTs.

```bash
# For macOS/Linux
export JWT_SECRET="your-super-secret-and-long-key"

# For Windows (Command Prompt)
set JWT_SECRET="your-super-secret-and-long-key"

# For Windows (PowerShell)
$env:JWT_SECRET="your-super-secret-and-long-key"
```

### 5. Run the Server

The application can be started directly using the `if __name__ == "__main__"` block in `api/index.py`.

```bash
python api/index.py
```

You should see output from Uvicorn indicating the server is running, typically on `http://127.0.0.1:8000`.