# CS336 Interactive

An interactive web-based learning platform for Stanford's **CS336: Language Modeling from Scratch** course.

![Status](https://img.shields.io/badge/status-functional-success)
![Python](https://img.shields.io/badge/python-3.10+-blue)
![License](https://img.shields.io/badge/license-educational-orange)

## Features

- 🚀 **Live Code Execution**: Run Python code directly in your browser with persistent IPython sessions
- 📚 **Interactive Lectures**: View lecture content with executable code examples
- ✏️ **Editable Assignments**: Work on assignments with auto-save functionality
- 🔬 **Full ML Stack**: PyTorch, NumPy, and all course dependencies pre-installed
- 💾 **Progress Tracking**: Assignment code automatically saved between sessions

## Quick Start

### Prerequisites

- Python 3.10 or higher
- [uv](https://github.com/astral-sh/uv) package manager (install with `curl -LsSf https://astral.sh/uv/install.sh | sh`)

### Installation

```bash
# Navigate to the project directory
cd cs336-interactive

# Install dependencies (this will download PyTorch, ~2GB)
uv sync

# Start the server
./run.sh
```

The server will start at **http://localhost:5000**

### Manual Start (Alternative)

```bash
uv run python -m backend.app
```

## Usage

### Viewing Lectures

1. Navigate to http://localhost:5000
2. Click on any lecture (e.g., "Lecture 1: Tokenization")
3. Read through the content
4. Edit and run code examples by clicking the "Run" button
5. Each page has its own Python session - variables persist within the page

### Working on Assignments

1. Click on an assignment (e.g., "Assignment 1: Basics")
2. Switch between files using the tabs
3. Edit the code in the CodeMirror editor
4. Click "Run" to test your code
5. Your changes are automatically saved every 2 seconds
6. Come back later - your progress is preserved!

### Keyboard Shortcuts

- **Ctrl/Cmd + Enter**: Run code in focused editor
- **Tab**: Indent (in code editor)

## Testing

Run the API tests to verify everything is working:

```bash
uv run python test_api.py
```

Expected output:
```
============================================================
CS336 Interactive API Tests
============================================================
Testing session creation...
Session created: [session-id]

Testing code execution...
...
All tests completed successfully!
============================================================
```

## Project Structure

```
cs336-interactive/
├── backend/              # Flask server + IPython kernel management
├── frontend/             # HTML templates, CSS, and JavaScript
├── content/              # Course materials (lectures & assignments)
├── data/                 # Saved assignment progress
├── docs/                 # Documentation
├── pyproject.toml        # Python dependencies
└── run.sh               # Startup script
```

For detailed architecture documentation, see [docs/PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md).

## Architecture Overview

```
Browser (HTML/CSS/JS)  ←→  Flask Backend  ←→  IPython Kernels
                              ↓
                         File Storage
                      (Assignment Saves)
```

- **Frontend**: CodeMirror editors, MathJax for LaTeX, responsive design
- **Backend**: Flask API with session-based kernel management
- **Execution**: Each page gets a fresh IPython kernel for code execution
- **Persistence**: Assignment code saved to JSON files

## Available Lectures

Interactive (with Python code):
- Lecture 1: Tokenization
- Lecture 2: PyTorch & Resource Accounting
- Lecture 6: Kernels & Triton
- Lecture 8: Parallelism
- Lecture 10: Inference
- Lecture 12: Evaluation
- Lecture 13: Data I
- Lecture 14: Data II
- Lecture 17: Alignment - RL II

PDF-only lectures (3, 4, 5, 7, 9, 11, 15, 16) are listed but interactive versions are not yet available.

## Available Assignments

All 5 assignments are available with starter code:
1. **Basics**: BPE tokenizer, Transformer, training loop
2. **Systems**: Kernels, parallelism, optimization
3. **Scaling**: Scaling laws, hyperparameter tuning
4. **Data**: Data processing, filtering, quality
5. **Alignment & RL**: RLHF, alignment techniques

## Dependencies

Core Python packages:
- **flask** - Web framework
- **ipykernel** - Code execution
- **jupyter-client** - Kernel communication
- **torch** - PyTorch for ML
- **transformers** - HuggingFace models
- **tiktoken** - OpenAI tokenizer
- **numpy** - Numerical computing

All dependencies are managed by `uv` and automatically installed.

## Troubleshooting

### Server won't start
```bash
# Check Python version
python --version  # Should be 3.10+

# Check uv is installed
uv --version

# Re-sync dependencies
uv sync
```

### Code execution errors
- Make sure the server is running
- Check browser console for JavaScript errors
- Verify the session ID is present on the page

### Assignment not saving
- Check that `data/assignment_saves/` directory exists
- Verify write permissions
- Look for network errors in browser developer tools

### Out of memory
- Close unused lecture/assignment tabs
- Restart the server to clear old kernels
- Reduce batch sizes in PyTorch code

## Performance Notes

- Each page creates a new IPython kernel (~200MB RAM)
- Kernels auto-cleanup after 1 hour of inactivity
- PyTorch with CUDA requires ~2GB additional RAM per session
- Recommended: 8GB+ RAM for comfortable usage

## Security Warning

⚠️ **This application is designed for LOCAL USE ONLY**

- No authentication required
- Code runs with your system privileges
- Can access your file system
- Not safe for public deployment without sandboxing

## Contributing

This is an educational project. To add features:

1. Read [docs/PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md)
2. Make your changes
3. Test with `test_api.py`
4. Update documentation

## Credits

- **Course Content**: Stanford CS336 (Spring 2025)
- **Original Materials**: https://stanford-cs336.github.io/spring2025/
- **Interactive Platform**: Custom implementation

## License

Course materials are from Stanford CS336. The interactive platform code is provided for educational purposes.

## Support

For issues with:
- **Course content**: See the official CS336 website
- **Interactive platform**: Check [docs/PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md) for troubleshooting

---

**Note**: This is a local development tool. For the official course, visit https://stanford-cs336.github.io/spring2025/
