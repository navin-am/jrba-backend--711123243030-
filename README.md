# Kalvi Reading Room â€“ Books REST API

## 1. Project Overview

The Kalvi Reading Room REST API is a backend application developed using Python, Flask, and SQLite.

It provides RESTful API endpoints to retrieve, search, create, update, and delete library book records. It also calculates the available copies of each book based on existing loan records.

---

## 2. Technologies Used

| Technology | Purpose |
| :--- | :--- |
| Python | Backend development |
| Flask | REST API development |
| SQLite | Database management |
| SQL | Database queries |
| curl | API testing |

---

## 3. Installation and Setup

### Step 1: Create a Virtual Environment

```bash
python -m venv .venv
```

### Step 2: Activate the Environment

Linux / macOS:

```bash
source .venv/bin/activate
```

Windows:

```cmd
.venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Start the Application

```bash
python app.py
```

API Base URL: `http://127.0.0.1:5000`

Database Initialization: The application automatically initializes the database by executing `schema.sql` and `seed.sql` when the default `library.db` file does not exist.

---

## 4. API Endpoints

The following REST API endpoints are provided for book management.

| HTTP Method | Endpoint | Description | Success Status |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Checks whether the API is running. | `200 OK` |
| `GET` | `/books` | Retrieves all books, with optional category and title search filters. | `200 OK` |
| `GET` | `/books/<id>` | Retrieves a specific book by its ID, including available copies. | `200 OK` |
| `POST` | `/books` | Creates a new book using JSON request data. | `201 Created` |
| `PUT` | `/books/<id>` | Replaces the details of an existing book. | `200 OK` |
| `DELETE` | `/books/<id>` | Deletes a book if it does not appear in any loan record. | `204 No Content` |

---

## 5. Book Search and Filtering

The `GET /books` endpoint supports two optional query parameters.

| Parameter | Description |
| :--- | :--- |
| `category` | Filters books by exact category, without case sensitivity. |
| `search` | Searches for a partial match in the book title, without case sensitivity. |

### Example Requests

Category Filter:

```text
/books?category=tamil
```

Title Search:

```text
/books?search=the
```

Combined Filters:

```text
/books?category=science&search=THE
```

Both filters can be used together in the same request.

---

## 6. Book JSON Response

Each book response includes its ID, title, author, category, total copies, and available copies.

### Example Response

```json
{
  "id": 1,
  "title": "Ponniyin Selvan",
  "author": "Kalki Krishnamurthy",
  "category": "Tamil",
  "copies": 3,
  "available": 1
}
```

---

## 7. HTTP Status Codes

| Status Code | Description |
| :--- | :--- |
| `200` | Request completed successfully. |
| `201` | Book created successfully. |
| `204` | Book deleted successfully. The response body is empty. |
| `404` | Requested book was not found. |
| `409` | Conflict: The book cannot be deleted because it appears in a loan record. |

---

## 8. API Testing

The API can be tested using `curl` or Postman.

Check API Health

```bash
curl -i http://127.0.0.1:5000/health
```

Retrieve All Books

```bash
curl -i http://127.0.0.1:5000/books
```

Filter Books by Category

```bash
curl -i "http://127.0.0.1:5000/books?category=tamil"
```

Search Books by Title

```bash
curl -i "http://127.0.0.1:5000/books?search=the"
```

---

## 9. Project Structure

| File / Folder | Purpose |
| :--- | :--- |
| `app.py` | Flask application and REST API endpoints. |
| `schema.sql` | SQLite database table definitions and constraints. |
| `seed.sql` | Initial library data. |
| `queries.sql` | SQL queries for library operations. |
| `requirements.txt` | Python package dependencies. |
| `.gitignore` | Specifies files and folders to exclude from Git. |
| `README.md` | Project documentation. |

---

## 10. Project Information

- Project: Kalvi Reading Room â€“ Books REST API
- Assessment: JRBA â€“ Back-end Developer
- Technologies: Python, Flask, SQLite
