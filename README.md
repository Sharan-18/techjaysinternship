# AI Chat Assistant

A ChatGPT-style conversational AI web application developed
as part of the Techjays AI Internship assessment.

The application uses Django for backend development and
Google Gemini for AI-powered conversational responses.

## Features

- User registration, login and logout
- AI-powered conversational responses
- New chat thread creation
- Automatic conversation title generation
- Persistent chat history
- Continuation of previous conversations
- Context-aware AI responses
- User-specific conversation access
- Conversation options menu
- Permanent conversation deletion with confirmation
- Automatic deletion of associated messages
- Protection against unauthorized conversation deletion
- Markdown rendering
- Code syntax highlighting
- Copy code functionality
- Responsive desktop and mobile interface
- Loading indicators
- Input validation and API error handling

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | Django |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite |
| AI Integration | Google Gemini API |
| Markdown Rendering | Python Markdown |
| HTML Sanitization | Bleach |
| Syntax Highlighting | Pygments |
| Environment Management | python-dotenv |
| Testing | Django TestCase, unittest.mock |
| Code Quality | Pylint, pylint-django |
| Version Control | Git and GitHub |

## Project Structure

```text
techjaysinternship/
|-- chat/
|   |-- migrations/
|   |-- static/
|   |-- templates/
|   |-- templatetags/
|   |-- models.py
|   |-- views.py
|   |-- urls.py
|   |-- services.py
|   `-- tests.py
|-- chatproject/
|   |-- settings.py
|   |-- urls.py
|   |-- asgi.py
|   `-- wsgi.py
|-- .env.example
|-- .gitignore
|-- manage.py
|-- requirements.txt
`-- README.md
```

## Installation and Setup

### 1. Clone the repository

Clone this repository using its GitHub URL and navigate
to the project directory.

```bash
git clone <repository-url>
cd techjaysinternship
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate the virtual environment.

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using
`.env.example` as a reference.

```dotenv
SECRET_KEY=your_django_secret_key
GEMINI_API_KEY=your_gemini_api_key
```

Generate a Django secret key using:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Obtain a Gemini API key from Google AI Studio:

https://aistudio.google.com/apikey

Replace the placeholder values in `.env` with your
actual keys.

Do not commit the `.env` file or expose secret keys.

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Run the development server

```bash
python manage.py runserver 8001
```

Open the application in your browser:

http://127.0.0.1:8001/

Create an account, log in and start a new conversation.

## Application Workflow

1. The user registers or logs into the application.
2. The user creates a new conversation or opens an
   existing conversation.
3. The user submits a message.
4. Django validates the request and conversation ownership.
5. The message is stored in the database.
6. Recent conversation history is passed to the AI service.
7. Google Gemini generates a response.
8. The response is stored and displayed to the user.

## Conversation Management

Users can create, access, continue and delete their
own conversations.

### Delete a Conversation

1. Locate the conversation in the chat history sidebar.
2. Click the three-dot conversation options button.
3. Select Delete chat.
4. Confirm or cancel the deletion.

When deletion is confirmed:

- The server validates the authenticated user's ownership.
- The conversation is permanently deleted.
- Associated user and assistant messages are automatically
  removed through Django's cascade deletion.
- The user is redirected to the home page.
- Other conversations remain unaffected.

Cancelling the confirmation preserves the conversation.

Deletion is permanent and cannot be undone.

## Automated Testing

Run the automated test suite:

```bash
python manage.py test chat
```

### Test Results

| Category | Passed |
|---|---|
| Authentication | 6/6 |
| Chat Ownership and Privacy | 4/4 |
| Chat Functionality and AI Integration | 6/6 |
| Chat Deletion and Security | 6/6 |
| Total | 22/22 |

Latest recorded test result: **All 22 tests passed.**

### Chat Deletion Test Coverage

- Successful deletion of an owned conversation
- Automatic deletion of associated messages
- Prevention of unauthorized conversation deletion
- Prevention of unauthenticated deletion requests
- Rejection of GET requests for deletion
- Rejection of deletion requests without a valid CSRF token

AI-related automated tests use mocked responses to avoid
external API calls and unnecessary API quota consumption.

## Code Quality

Run Pylint:

```bash
pylint --load-plugins=pylint_django --django-settings-module=chatproject.settings chat chatproject manage.py
```

Latest recorded Pylint score: **9.60/10**

Minimum assessment requirement: **8/10**

Run the Django system check:

```bash
python manage.py check
```

Latest recorded result: No issues identified.

## Security Measures

- Django authentication and password hashing
- CSRF protection
- Login-required access restrictions
- User-specific conversation ownership validation
- POST-only conversation creation and deletion
- Protection against unauthorized conversation deletion
- Environment-based secret management
- Sanitized AI-generated Markdown
- Server-side input validation

## Current Limitations

- AI responses depend on Gemini API availability and quota.
- AI-generated information may contain inaccuracies.
- AI context is limited to the 20 most recent messages
  in a conversation.
- Deleted conversations cannot be recovered through
  the application.
- SQLite is used for local development.
- The application is configured for development rather
  than production deployment.
- Automated AI tests verify integration behaviour using
  mocked responses, not live model accuracy.

## Future Enhancements

- Retrieval-Augmented Generation (RAG)
- Document upload and document-based question answering
- Conversation search and renaming
- Production deployment configuration

## Author

Sharan B.

Developed as part of the Techjays AI Internship assessment.