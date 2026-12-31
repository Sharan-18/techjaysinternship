# AI Chat & Document Assistant

A ChatGPT-style conversational AI and Retrieval-Augmented Generation (RAG) web application developed as part of the Techjays AI Internship assessment.

The application uses Django for backend development, Google Gemini for AI-powered responses, and ChromaDB for document embedding storage and retrieval.

## Assessment Tasks

| Task | Description | Implementation Status |
|---|---|---|
| Task 1 | ChatGPT-like application with authentication and persistent conversation history | Implemented |
| Task 2 | Document upload and AI-powered document question answering using RAG | Implemented |

Both tasks are integrated into a single Django project with separate application modules.

## Features

### Conversational AI Assistant

- User registration, login and logout
- AI-powered conversational responses
- New chat thread creation
- Automatic conversation title generation
- Persistent chat history
- Continuation of previous conversations
- Context-aware AI responses
- User-specific conversation access
- Conversation deletion with confirmation
- Automatic deletion of associated messages
- Markdown rendering and syntax highlighting
- Copy code functionality
- Responsive desktop and mobile interface
- Loading indicators
- Input validation and API error handling

### RAG Document Assistant

- PDF document upload
- Maximum upload size of 10 MB
- Automatic PDF text extraction
- Recursive text chunking
- Gemini embedding generation
- Persistent vector storage using ChromaDB
- Automatic document indexing
- Semantic similarity-based retrieval
- Adaptive context retrieval
- Document summarization
- Document-specific question answering
- Context-grounded response generation
- Unavailable information handling
- Structured Markdown responses
- User-specific document access
- Integrated navigation between Chat and Document Assistant

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | Django |
| Frontend | HTML, CSS, JavaScript |
| Relational Database | SQLite |
| Generative AI | Google Gemini API |
| Generation Model | gemini-3.5-flash-lite |
| Embedding Model | gemini-embedding-001 |
| Vector Database | ChromaDB |
| PDF Processing | pypdf |
| Text Chunking | LangChain Text Splitters |
| Markdown Rendering | Python Markdown |
| HTML Sanitization | Bleach |
| Syntax Highlighting | Pygments |
| Environment Management | python-dotenv |
| Testing | Django TestCase, unittest.mock |
| Code Quality | Pylint, pylint-django |
| Version Control | Git and GitHub |

## System Architecture

```text
                         User
                           |
                    Web Interface
                           |
                     Django Backend
                           |
                Authentication Layer
                           |
             +-------------+-------------+
             |                           |
       Chat Assistant             Document Assistant
             |                           |
      Conversation History         PDF Processing
             |                           |
          SQLite                  Text Chunking
             |                           |
             |                   Gemini Embeddings
             |                           |
             |                        ChromaDB
             |                           |
             |                   Context Retrieval
             |                           |
             +-------------+-------------+
                           |
                      Gemini API
                           |
                    AI Response
                           |
                   Markdown Rendering
                           |
                          User
```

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
|-- rag/
|   |-- migrations/
|   |-- templates/
|   |-- models.py
|   |-- forms.py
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

```bash
git clone https://github.com/Sharan-18/techjaysinternship.git
cd techjaysinternship
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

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

Create a `.env` file in the project root using `.env.example` as a reference.

```dotenv
SECRET_KEY=your_django_secret_key
GEMINI_API_KEY=your_gemini_api_key
```

Generate a Django secret key:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Obtain a Gemini API key from Google AI Studio:

https://aistudio.google.com/apikey

Replace the placeholder values with your actual keys.

Never commit the `.env` file or expose secret keys.

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Run the development server

```bash
python manage.py runserver
```

Open the application:

http://127.0.0.1:8000/

Create an account and log in to access the application.

## Task 1 — Conversational AI Workflow

1. The user registers or logs into the application.
2. The user creates or opens a conversation.
3. The user submits a message.
4. Django validates the request and conversation ownership.
5. The message is stored in SQLite.
6. Recent conversation history is passed to the Gemini API.
7. Gemini generates a response.
8. The response is stored and displayed using sanitized Markdown rendering.

## Task 2 — RAG Workflow

### Document Indexing

```text
PDF Upload
    |
Input Validation
    |
Text Extraction
    |
Text Chunking
    |
Embedding Generation
    |
ChromaDB Vector Storage
```

The application extracts readable text from uploaded PDF documents using pypdf.

LangChain's RecursiveCharacterTextSplitter divides the extracted text into overlapping chunks.

Chunking configuration:

| Parameter | Value |
|---|---|
| Chunk Size | 1000 characters |
| Chunk Overlap | 200 characters |
| Embedding Model | gemini-embedding-001 |
| Similarity Metric | Cosine similarity |

Each chunk is stored with document ID, user ID and chunk index metadata.

### Document Question Answering

```text
User Question
    |
User and Document Ownership Validation
    |
Adaptive Context Retrieval
    |
Context-Grounded Prompt
    |
Gemini Response Generation
    |
Sanitized Markdown Rendering
    |
Final Answer
```

### Adaptive Context Retrieval

The application selects its retrieval approach based on the number of indexed chunks in the selected document.

| Document Size | Retrieval Strategy |
|---|---|
| No indexed chunks | Return an unavailable information response |
| 1–10 chunks | Retrieve all chunks in their original order |
| More than 10 chunks | Retrieve the six most relevant chunks using semantic similarity |

This approach improves context coverage for smaller documents while limiting the context supplied to the model for larger documents.

### Prompt Engineering

The document assistant uses structured prompts containing:

- Role-based instructions
- Context grounding
- Response formatting guidelines
- Document and question delimiters
- Numerical accuracy instructions
- Multiple-question handling
- Uncertainty handling
- Instructions to resist prompt injection
- Unavailable information handling

When the required information is not supported by the retrieved context, the model is instructed to respond:

> The requested information is not available in the document.

These measures reduce hallucination risks but do not guarantee factual accuracy.

## How to Use the Document Assistant

1. Log into the application.
2. Select Document Assistant from the sidebar.
3. Enter a document title.
4. Select a readable PDF file.
5. Click Upload Document.
6. Wait for automatic document processing and indexing.
7. Select the uploaded document.
8. Enter a question about the document.
9. Click Ask AI to generate a response.

## Conversation Management

Users can create, access, continue and delete their own conversations.

To delete a conversation:

1. Locate the conversation in the sidebar.
2. Click the three-dot options button.
3. Select Delete chat.
4. Confirm or cancel the deletion.

The server validates conversation ownership before deletion. Associated messages are automatically removed through Django's cascade deletion.

Deletion is permanent and cannot be undone.

## Automated Testing

Run the chat test suite:

```bash
python manage.py test chat
```

## Automated Testing

Run the complete automated test suite:

```bash
python manage.py test
```

### Final Automated Test Results

| Category | Passed |
|---|---|
| Authentication | 6/6 |
| Chat Ownership and Privacy | 4/4 |
| Chat Functionality and AI Integration | 6/6 |
| Chat Deletion and Security | 6/6 |
| RAG Document Assistant | 14/14 |
| **Total** | **36/36** |

- Test success rate: 100%
- Failed tests: 0
- Execution time: 17.777 seconds
- Django system check: No issues identified
- Last tested: 31 December 2026

### RAG Automated Test Coverage

- Authentication and access restrictions
- Document listing privacy
- Document ownership validation
- Unauthorized question submission prevention
- PDF upload and indexing invocation
- Invalid file extension rejection
- Document indexing failure handling
- Document-based question answering
- Empty question validation
- Unavailable information response handling
- AI generation failure handling

### RAG Manual Verification

| Test | Result |
|---|---|
| PDF upload | Passed |
| PDF text extraction | Passed |
| Automatic document indexing | Passed |
| Document-specific question answering | Passed |
| Document overview generation | Passed |
| Out-of-context question handling | Passed |
| Markdown rendering | Passed |
| Chat and RAG navigation | Passed |
| User-specific document listing | Passed |
| Unauthorized direct document access | Passed |

### Testing Methodology

External AI services and document indexing are mocked where appropriate to avoid unnecessary API calls and isolate application behaviour.

Expected warning messages during failure simulation tests demonstrate application error handling.

Manual verification was performed to evaluate document processing, retrieval and AI-generated responses.

All 36 automated tests passed successfully. Automated RAG testing and final regression testing have been completed

## Code Quality

Run Pylint:

```bash
pylint --load-plugins=pylint_django --django-settings-module=chatproject.settings chat rag chatproject manage.py
```

Latest recorded Pylint score: **9.41/10**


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
- User-specific document ownership validation
- User and document metadata filtering during retrieval
- POST-only conversation creation and deletion
- Environment-based secret management
- Sanitized AI-generated Markdown
- Server-side input validation
- PDF extension and file size validation
- Git exclusion of sensitive files and local data

The following files and directories are excluded from version control:

```text
.env
venv/
db.sqlite3
media/
chroma_db/
__pycache__/
```

## Data Privacy

Uploaded documents are stored locally, and extracted document content is processed using the Google Gemini API for embedding generation and response generation.

Users should upload only documents they have permission to process and share with the external AI service.

## Current Limitations

- AI responses depend on Gemini API availability and quota.
- AI-generated responses may contain inaccuracies.
- Conversation context is limited to the 20 most recent messages.
- Only PDF documents are currently supported.
- Scanned PDFs without readable text are not supported.
- Large document summaries may omit information due to retrieval limits.
- Document question-answer history is not currently persisted.
- Document deletion is not currently available through the user interface.
- Prompt-based safeguards do not completely eliminate prompt injection or hallucination risks.
- SQLite and local ChromaDB storage are used for development.
- The application is configured for local development rather than production deployment.

## Future Enhancements

- Support for additional document formats
- OCR for scanned PDF documents
- Source citations and page references
- Advanced retrieval and reranking
- Document deletion and management
- Persistent document question-answer history
- Automated RAG quality evaluation
- Conversation search and renaming
- Production deployment configuration

## Author

Sharan B.

Developed as part of the Techjays AI Internship assessment.