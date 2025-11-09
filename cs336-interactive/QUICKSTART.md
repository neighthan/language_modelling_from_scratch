# Quick Start Guide

## Get Started in 3 Steps

### 1. Start the Server

```bash
cd cs336-interactive
./run.sh
```

The server will start at http://localhost:5000

### 2. Open Your Browser

Navigate to: **http://localhost:5000**

You'll see the home page with all lectures and assignments.

### 3. Try It Out!

**Test a Lecture:**
1. Click "Lecture 1: Tokenization"
2. Scroll to any code example
3. Click the "Run" button
4. See the output appear below the code

**Test an Assignment:**
1. Click "Assignment 1: Basics"
2. Edit the code in any file
3. Click "Run" to test your changes
4. Your code is automatically saved!

## Example Code to Run

Try running this in Lecture 1:

```python
import tiktoken

# Load the GPT-4 tokenizer
enc = tiktoken.get_encoding("cl100k_base")

# Tokenize some text
text = "Hello, Stanford CS336!"
tokens = enc.encode(text)
print(f"Text: {text}")
print(f"Tokens: {tokens}")
print(f"Decoded: {enc.decode(tokens)}")
```

## Tips

- **Ctrl+Enter** to run code quickly
- Each page has its own Python session
- Variables persist within a page
- Assignment progress auto-saves every 2 seconds
- PyTorch and NumPy are already imported and ready to use

## What's Included

✅ **9 Interactive Lectures** with executable Python code
✅ **5 Complete Assignments** with starter code
✅ **Full ML Environment** (PyTorch 2.9, NumPy, Transformers)
✅ **CUDA Support** (if available on your system)
✅ **Auto-Save** for assignments
✅ **Persistent Sessions** per page

## Verified Working

The following have been tested and work:
- ✅ Home page loads
- ✅ Lecture pages load with session IDs
- ✅ Assignment pages load with code editors
- ✅ Python code executes successfully
- ✅ Session persistence works
- ✅ NumPy and PyTorch are available
- ✅ CUDA is available (if GPU present)
- ✅ Assignment save/load works

## Need Help?

- **Full Documentation**: See `docs/PROJECT_STRUCTURE.md`
- **README**: See `README.md` for troubleshooting
- **API Tests**: Run `uv run python test_api.py`

## System Requirements

- Python 3.10+
- 8GB+ RAM recommended
- ~3GB disk space (for PyTorch and dependencies)
- Modern web browser (Chrome, Firefox, Safari, Edge)

Enjoy learning about language models! 🚀
