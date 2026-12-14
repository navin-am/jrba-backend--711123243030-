Kalvi Reading Room

A Flask and SQLite backend API for managing library books, members and book loans.

How to Run

1. Create a virtual environment

python -m venv .venv

2. Activate the environment

source .venv/bin/activate

3. Install dependencies

pip install -r requirements.txt

4. Start the application

python app.py

API Base URL: "http://127.0.0.1:5000"

The database is initialized automatically if "library.db" does not exist.

API Endpoints

Method| Path| Description| Success Status
GET| "/health"| Check API status| 200
GET| "/books"| Retrieve all books with optional category and title search filters| 200
GET| "/books/<id>"| Retrieve a book by ID| 200
POST| "/books"| Create a new book| 201
PUT| "/books/<id>"| Update an existing book| 200
DELETE| "/books/<id>"| Delete a book without loan records| 204
POST| "/loans"| Create a book loan| 201
POST| "/loans/<id>/return"| Return a book and calculate its fine| 200
GET| "/members/<id>/summary"| Retrieve a member's loan summary| 200
