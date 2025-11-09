# CS336 Interactive - Project Structure and Documentation

## Overview

CS336 Interactive is a web-based interactive learning platform for Stanford's CS336: Language Modeling from Scratch course. It provides:

- **Interactive Lectures**: View lecture content with executable Python code blocks
- **Editable Assignments**: Work on assignments with persistent code storage
- **Live Code Execution**: Run Python code in isolated IPython kernel sessions
- **PyTorch Integration**: Full access to PyTorch, NumPy, and other ML libraries

## Architecture

The application follows a client-server architecture:

```
┌─────────────────┐         ┌──────────────────┐         ┌─────────────────┐
│   Web Browser   │ ◄─────► │  Flask Backend   │ ◄─────► │ IPython Kernels │
│  (HTML/CSS/JS)  │  HTTP   │  (Python API)    │  Pipes  │  (Code Exec)    │
└─────────────────┘         └──────────────────┘         └─────────────────┘
                                      │
                                      ▼
                            ┌──────────────────┐
                            │  File Storage    │
                            │  (Assignments)   │
                            └──────────────────┘
```

### Key Design Decisions

1. **Session-based Kernels**: Each page load creates a fresh IPython kernel session
   - Lectures: New session per page (no persistence needed)
   - Assignments: New session per page BUT code is persisted to disk

2. **Persistent Storage**: Assignment code is auto-saved to JSON files
   - Location: `data/assignment_saves/assignment_N.json`
   - Format: `{filename: code_content}`

3. **Content Parsing**: Lecture Python files are parsed at request time
   - Extracts text, images, links, and code blocks
   - Identifies executable code via `@inspect` comments

## Directory Structure

```
cs336-interactive/
├── backend/                      # Python backend code
│   ├── __init__.py              # Package init
│   ├── app.py                   # Flask application & routes
│   ├── kernel_manager.py        # IPython kernel management
│   └── content_parser.py        # Lecture content extraction
│
├── frontend/                     # Web frontend
│   ├── templates/               # Jinja2 HTML templates
│   │   ├── base.html           # Base template with nav
│   │   ├── index.html          # Home page
│   │   ├── lecture.html        # Lecture viewer
│   │   └── assignment.html     # Assignment editor
│   │
│   └── static/                  # Static assets
│       ├── css/
│       │   └── style.css       # Main stylesheet
│       └── js/
│           └── main.js         # Code execution logic
│
├── content/                      # Course materials (git clones)
│   ├── lectures/
│   │   └── spring2025-lectures/ # Lecture Python files & PDFs
│   └── assignments/
│       ├── assignment1-basics/
│       ├── assignment2-systems/
│       ├── assignment3-scaling/
│       ├── assignment4-data/
│       └── assignment5-alignment/
│
├── data/                         # Runtime data
│   └── assignment_saves/        # Persisted assignment code
│       ├── assignment_1.json
│       ├── assignment_2.json
│       └── ...
│
├── docs/                         # Documentation
│   └── PROJECT_STRUCTURE.md     # This file
│
├── pyproject.toml               # uv package configuration
├── uv.lock                      # Locked dependencies
├── run.sh                       # Startup script
└── test_api.py                  # API tests

```

## Core Components

### 1. Kernel Manager (`backend/kernel_manager.py`)

Manages IPython kernel lifecycle:

- **SessionKernelManager**: Singleton that creates/manages kernels
- **create_session()**: Spawns new IPython kernel, returns session ID
- **execute_code()**: Runs code in specified session, returns output/errors
- **close_session()**: Shuts down kernel and cleans up

**Key Features:**
- Queue-based message handling for kernel I/O
- Timeout support (default 30s)
- Automatic idle session cleanup (1 hour)
- Supports stdout, stderr, display data, and errors

### 2. Content Parser (`backend/content_parser.py`)

Extracts structured content from lecture Python files:

- **LectureContentParser**: AST-based parser for lecture files
  - Identifies `text()`, `image()`, `link()` calls
  - Extracts code blocks marked with `@inspect` comments
  - Returns list of content items with types

- **extract_code_blocks()**: Convenience function to get executable code

**Parsing Strategy:**
1. Parse Python file into AST
2. Walk function definitions (ignore class methods)
3. Extract expression statements (text/image/link calls)
4. Extract assignments with `@inspect` markers
5. Return structured content list

### 3. Flask Application (`backend/app.py`)

Main web server with routes:

**Page Routes:**
- `GET /` - Home page
- `GET /lecture/<num>` - Lecture viewer (creates kernel session)
- `GET /assignment/<num>` - Assignment editor (creates kernel session)

**API Routes:**
- `POST /api/create_session` - Create new kernel session
- `POST /api/execute` - Execute code in session
- `POST /api/save_assignment` - Save assignment progress
- `POST /api/close_session` - Close kernel session

**Data Flow:**
1. User requests lecture/assignment page
2. Server creates new IPython kernel session
3. Server parses content (lectures) or loads files (assignments)
4. Server renders template with session ID
5. Frontend sends code execution requests with session ID
6. Backend executes code in corresponding kernel
7. Results returned to frontend as JSON

### 4. Frontend (`frontend/`)

**Templates:**
- **base.html**: Shared navigation, footer, CSS/JS includes
- **index.html**: Course overview with lecture/assignment cards
- **lecture.html**: Renders lecture content with CodeMirror editors
- **assignment.html**: Multi-file editor with tabs and auto-save

**JavaScript (`main.js`):**
- `runCode()`: Execute code from editor, display results
- `resetCode()`: Restore original code
- CodeMirror initialization for syntax highlighting
- Keyboard shortcuts (Ctrl+Enter to run)

**Assignment-specific (`assignment.html` script):**
- `switchFile()`: Tab switching between files
- `saveAssignment()`: Persist all files to backend
- Auto-save on change (2-second debounce)
- Session cleanup on page unload

## Data Models

### Lecture Metadata
```python
{
    'num': int,           # Lecture number
    'title': str,         # Lecture title
    'file': str | None,   # Python file name (if interactive)
    'pdf': str | None     # PDF path (if non-interactive)
}
```

### Assignment Metadata
```python
{
    'num': int,          # Assignment number
    'title': str,        # Assignment title
    'dir': str           # Directory name in content/assignments/
}
```

### Content Item (from parser)
```python
{
    'type': 'text' | 'image' | 'link' | 'code',
    'content': str,      # For text/code
    'src': str,          # For images
    'url': str,          # For links
    'title': str,        # For links
    'width': int | None, # For images
    'executable': bool   # For code
}
```

### Execution Result
```python
{
    'status': 'ok' | 'error',
    'output': str,       # stdout content
    'error': str         # stderr/traceback
}
```

### Assignment Save Format
```json
{
    "filename1.py": "code content...",
    "filename2.py": "code content...",
    ...
}
```

## Adding New Features

### Adding a New Lecture

1. Add lecture to `LECTURES` list in `backend/app.py`:
   ```python
   {'num': X, 'title': 'Title', 'file': 'lecture_XX.py'}
   ```

2. Ensure lecture file exists in `content/lectures/spring2025-lectures/`

3. Update navigation in `frontend/templates/base.html` if desired

### Adding a New Assignment

1. Clone assignment repo to `content/assignments/`

2. Add to `ASSIGNMENTS` list in `backend/app.py`:
   ```python
   {'num': X, 'title': 'Title', 'dir': 'assignmentX-name'}
   ```

3. Update navigation in `frontend/templates/base.html`

### Enhancing Content Parser

To extract additional content types:

1. Add new `_extract_XXX_call()` method to `LectureContentParser`
2. Call it from `_extract_expr_content()`
3. Define new content type structure
4. Update `lecture.html` template to render new type

Example for extracting `code()` calls:
```python
def _extract_code_call(self, call_node: ast.Call):
    if call_node.args:
        code = call_node.args[0].value
        self.content.append({
            'type': 'code_block',
            'code': code,
            'language': 'python'
        })
```

### Adding PDF Content Extraction

For lectures with PDFs only, extract content:

1. Add PyMuPDF processing to `content_parser.py`:
   ```python
   import fitz  # PyMuPDF

   def extract_pdf_content(pdf_path):
       doc = fitz.open(pdf_path)
       # Extract text and images
       # Return structured content
   ```

2. Call from `app.py` lecture route when `pdf` field is set

3. Extract images to `frontend/static/images/lectures/`

### Custom Code Preprocessors

Add preprocessing before execution (e.g., auto-imports):

```python
# In kernel_manager.py execute_code()
def preprocess_code(code: str) -> str:
    """Add common imports automatically"""
    preamble = """
import numpy as np
import torch
import matplotlib.pyplot as plt
"""
    return preamble + "\n" + code
```

### Performance Monitoring

Add execution timing:

```python
# In kernel_manager.py
import time

start = time.time()
# ... execute code ...
elapsed = time.time() - start

return {
    'status': status,
    'output': output,
    'error': error,
    'execution_time': elapsed
}
```

Display in frontend:
```javascript
// In main.js
if (data.execution_time) {
    console.log(`Executed in ${data.execution_time.toFixed(2)}s`);
}
```

## Dependencies

Core dependencies (see `pyproject.toml`):

- **flask**: Web framework
- **ipykernel**: IPython kernel for code execution
- **jupyter-client**: Kernel communication
- **torch**: PyTorch for ML
- **tiktoken**: Tokenization (used in lectures)
- **numpy**: Numerical computing
- **pymupdf**: PDF processing (future use)

Frontend dependencies (CDN):
- **CodeMirror**: Code editor with syntax highlighting
- **MathJax**: LaTeX math rendering

## Testing

Run API tests:
```bash
uv run python test_api.py
```

Tests verify:
- Session creation
- Code execution
- Session persistence
- NumPy/PyTorch availability
- Session cleanup

## Running the Application

### Development Mode

```bash
# Using the startup script
./run.sh

# Or manually
uv run python -m backend.app
```

Access at: http://localhost:5000

### Production Deployment

For production, use a WSGI server:

```bash
# Install gunicorn
uv add gunicorn

# Run with gunicorn
uv run gunicorn -w 4 -b 0.0.0.0:5000 backend.app:app
```

**Important**: Kernel cleanup should be more aggressive in production:
- Reduce `cleanup_interval` in `kernel_manager.py`
- Add periodic cleanup task
- Monitor memory usage

## Security Considerations

**Current Status**: This is designed for LOCAL USE ONLY.

**Why**:
1. **Arbitrary Code Execution**: Users can run any Python code
2. **No Authentication**: Anyone can create sessions
3. **No Rate Limiting**: Unlimited kernel creation
4. **File System Access**: Code can read/write files

**If Deploying Publicly**:
1. Add user authentication
2. Sandbox code execution (Docker containers)
3. Rate limit API endpoints
4. Validate/sanitize all inputs
5. Add resource limits per session
6. Use HTTPS
7. Implement CSRF protection

## Troubleshooting

### Kernel Won't Start
- Check Python version (3.10+)
- Verify ipykernel installed: `uv run python -c "import ipykernel"`
- Check available memory

### Code Execution Timeout
- Increase timeout in `kernel_manager.py`
- Check for infinite loops in code
- Monitor kernel process

### Assignment Not Saving
- Verify `data/assignment_saves/` directory exists
- Check file permissions
- Look for JavaScript errors in browser console

### Import Errors in Code
- Add dependency to `pyproject.toml`
- Run `uv sync`
- Restart Flask server

## Future Enhancements

### High Priority
1. **PDF Content Extraction**: Parse PDF lectures, extract images
2. **Better Error Display**: Syntax highlighting for tracebacks
3. **Code Completion**: Integrate with language server
4. **Output Visualization**: Render matplotlib plots inline

### Medium Priority
5. **User Accounts**: Save progress per user
6. **Collaborative Editing**: Real-time multi-user sessions
7. **Assignment Testing**: Run unit tests on submitted code
8. **Leaderboard Integration**: Track performance metrics

### Low Priority
9. **Mobile Optimization**: Better responsive design
10. **Dark Mode**: Theme toggle
11. **Export Functionality**: Download assignments as notebooks
12. **Video Integration**: Embed lecture videos

## Contributing

To add features or fix bugs:

1. Create new branch
2. Make changes
3. Test with `test_api.py`
4. Update this documentation
5. Submit pull request

## License

This project uses course materials from Stanford CS336, which are publicly available. The interactive platform code is separate from the course content.

## Contact

For questions about this interactive platform, please refer to the original course website: https://stanford-cs336.github.io/spring2025/
