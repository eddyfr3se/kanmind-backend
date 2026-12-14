# KanMind Backend

A Django REST API for the Developer Akademie KanMind school project.
It supports user registration, login, boards, tasks and comments.

**[Open the live KanMind demo](https://chris-rauch.developerakademie.org/pages/auth/login.html)**
Choose **Guest Log in** to try the demo.

[Installation](#installation) · [Start](#start-the-backend) ·
[Frontend](#frontend) · [Tests](#tests) · [Development diary](DEVELOPMENT_DIARY.md)

## Installation

Requirements: Python 3.14 (used locally), pip and Git.
The backend uses Django, Django REST Framework and SQLite.

Run these commands on macOS or Linux:

```bash
git clone https://github.com/eddyfr3se/kanmind-backend.git
cd kanmind-backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Generate a local secret key:

```bash
python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
```

Open `.env` and replace the placeholder with that key. Keep the surrounding
quotes. Django loads this file automatically with `python-dotenv`.
Do not share the key or upload `.env`.

Prepare the database:

```bash
python manage.py migrate
python manage.py createsuperuser
```

The superuser is for Django admin. Use the registration API or frontend to
create a normal application account.

## Start the backend

In a new terminal, run from the backend directory:

```bash
source .venv/bin/activate
python manage.py runserver 8000
```

- API base URL: http://127.0.0.1:8000/api/
- Admin: http://127.0.0.1:8000/admin/
- Stop the server with Control+C.

## Frontend

Use the [Academy frontend](https://github.com/Developer-Akademie-Backendkurs/project.KanMind)
in a separate folder. From the backend directory:

```bash
git clone https://github.com/Developer-Akademie-Backendkurs/project.KanMind.git ../KanMind_Frontend
```

Skip cloning if the folder already exists. In its `shared/js/config.js`, set:

```javascript
const API_BASE_URL = 'http://127.0.0.1:8000/api/';
```

Keep the backend running. Start the frontend with Live Server, or open a second
terminal in the backend directory and run:

```bash
source .venv/bin/activate
python -m http.server 5500 --bind 127.0.0.1 --directory ../KanMind_Frontend
```

Open http://127.0.0.1:5500/pages/auth/login.html and register a local test user.
The backend allows the local frontend origins on port 5500.
Keep the frontend's license and origin notices.

## Authentication and API

Login and registration return a token. Send it with protected requests:

```http
Authorization: Token <token>
```

The API provides the 16 operations for registration, login, email lookup,
boards, tasks and comments described in the
[official endpoint documentation](https://cdn.developerakademie.com/courses/Backend/EndpointDoku/index.html?name=kanmind).

## Tests

Import these files into the Postman desktop app:

- [Regression collection](postman/kanmind-regression.postman_collection.json)
- [Environment example](postman/kanmind-local.postman_environment.example.json)

Set `base_url` to `http://127.0.0.1:8000/api` in your selected Postman environment.
Set up the local test accounts and private variables as described in
[TEST_RESULTS.md](postman/TEST_RESULTS.md), then run the collection in order.
Use new test data for deletion tests.

Recorded local results:

- Full regression run on 22 October 2026: 172 requests, 387 assertions passed.
- Separate final fixes run: 14 requests, 27 assertions passed.
- Fresh installation, migrations and admin login checked successfully.

The mentor reported 100% in the project review. The setup instructions have
been simplified, and board and comment counters now load with the database query.

## Notes

- This is a local development setup with `DEBUG = True`.
- The earlier custom-user version used different initial migrations. Keep an
  old database separate; do not try to upgrade it by simply running `migrate`.
- The frontend's preset guest account is not created automatically. For local
  guest login, create a fictional test account and configure `GUEST_LOGIN` in
  the separate frontend. Keep its credentials private.
- The local frontend includes a task-status display fix. In
  `pages/board/board.js`, the successful branch of `modifyTaskStatus` updates
  the open task before calling `loadAndRenderTasks()`:

  ```javascript
  if (currentTask && currentTask.id === id) {
      currentTask.status = response.data.status;
  }
  ```

- When a removed member opens a board's direct link, the frontend shows an
  empty placeholder instead of an access-denied message.
- Detailed daily notes and earlier test stages are in the
  [development diary](DEVELOPMENT_DIARY.md).
