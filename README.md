Kalvi Reading Room – Backend API

A REST API built using Python, Flask and SQLite for managing books in the Kalvi Reading Room library.

Technologies Used

- Python
- Flask
- SQLite3

Project Setup

1. Clone the repository

git clone YOUR_GITHUB_REPOSITORY_URL
cd YOUR_REPOSITORY_FOLDER

2. Create a virtual environment

python -m venv .venv

3. Activate the environment

source .venv/bin/activate

4. Install dependencies

pip install -r requirements.txt

5. Run the application

python app.py

The API runs at:

"http://127.0.0.1:5000"

The database is initialized automatically when the database file does not exist.

API Endpoints

Method| Endpoint| Description| Success Status
GET| "/health"| Checks API health| 200
GET| "/books"| Retrieves all books| 200
GET| "/books?category=tamil"| Filters books by category| 200
GET| "/books?search=the"| Searches books by title| 200
GET| "/books?category=science&search=THE"| Filters by category and title| 200
GET| "/books/<id>"| Retrieves a specific book| 200
POST| "/books"| Creates a new book| 201
PUT| "/books/<id>"| Updates an existing book| 200
DELETE| "/books/<id>"| Deletes a book| 204

Error Responses

Status Code| Description
404| Book not found
409| Book cannot be deleted because it has loans

Running the Application

python app.py

Testing

Use curl or Postman to test the API endpoints.
