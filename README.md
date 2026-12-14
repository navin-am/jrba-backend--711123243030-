Kalvi Reading Room – Backend API

A RESTful API for managing books in a library using Python, Flask and SQLite.

Technologies Used

- Python 3
- Flask
- SQLite3
- REST API
- JSON

Project Setup

1. Clone the Repository

Clone the project repository and navigate to the project directory.

2. Create a Virtual Environment

python3 -m venv .venv

3. Activate the Virtual Environment

source .venv/bin/activate

4. Install Dependencies

pip install -r requirements.txt

5. Run the Application

python app.py

The Flask application will start at:

API Base URL: "http://127.0.0.1:5000"

The application uses SQLite for database storage. The database is initialized automatically when the application starts and the database file does not exist.

API Endpoints

HTTP Method| Endpoint| Description| Success Status
GET| "/health"| Checks whether the API is running.| 200 OK
GET| "/books"| Retrieves all books with their availability.| 200 OK
GET| "/books?category=tamil"| Retrieves books filtered by category.| 200 OK
GET| "/books?search=the"| Searches books by title.| 200 OK
GET| "/books?category=science&search=THE"| Filters books by category and title together.| 200 OK
GET| "/books/<id>"| Retrieves a specific book by its ID.| 200 OK
POST| "/books"| Adds a new book to the library.| 201 Created
PUT| "/books/<id>"| Updates an existing book.| 200 OK
DELETE| "/books/<id>"| Deletes a book if it has no loan records.| 204 No Content

Example API Responses

Health Check

Request:

GET /health

Response:

{
    "status": "ok"
}

Get All Books

Request:

GET /books

Response:

{
    "count": 10,
    "books": []
}

The actual response contains the book records, including their availability.

Error Responses

HTTP Status| Description
404 Not Found| The requested book does not exist.
409 Conflict| The book cannot be deleted because it has loans.

Testing the API

The API can be tested using curl from the terminal.

Example:

curl -i http://127.0.0.1:5000/health

To retrieve all books:

curl -i http://127.0.0.1:5000/books

Project Structure

project/
├── app.py
├── schema.sql
├── seed.sql
├── queries.sql
├── requirements.txt
├── README.md
├── .gitignore
└── .venv/

The ".venv/" directory is local to the development environment and should not be committed to Git.

Developer

Role: Back-end Developer
Project: Kalvi Reading Room
Assessment: JRBA Back-end Developer Practical Task
