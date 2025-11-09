"""
Flask application for CS336 Interactive.
Serves lecture and assignment pages with interactive Python code execution.
"""

import json
import os
from pathlib import Path
from flask import Flask, render_template, request, jsonify, session
import secrets

from backend.kernel_manager import kernel_manager
from backend.content_parser import LectureContentParser, extract_code_blocks

app = Flask(__name__,
            template_folder='../frontend/templates',
            static_folder='../frontend/static')
app.secret_key = secrets.token_hex(16)

# Paths
PROJECT_ROOT = Path(__file__).parent.parent
LECTURES_DIR = PROJECT_ROOT / 'content' / 'lectures' / 'spring2025-lectures'
ASSIGNMENTS_DIR = PROJECT_ROOT / 'content' / 'assignments'
DATA_DIR = PROJECT_ROOT / 'data'
ASSIGNMENT_SAVES_DIR = DATA_DIR / 'assignment_saves'

# Ensure directories exist
ASSIGNMENT_SAVES_DIR.mkdir(parents=True, exist_ok=True)

# Lecture metadata
LECTURES = [
    {'num': 1, 'title': 'Tokenization', 'file': 'lecture_01.py'},
    {'num': 2, 'title': 'PyTorch & Resource Accounting', 'file': 'lecture_02.py'},
    {'num': 3, 'title': 'Architectures & Hyperparameters', 'file': None, 'pdf': 'nonexecutable/2025 Lecture 3 - architecture.pdf'},
    {'num': 4, 'title': 'Mixture of Experts', 'file': None, 'pdf': 'nonexecutable/2025 Lecture 4 - MoEs.pdf'},
    {'num': 5, 'title': 'GPUs', 'file': None, 'pdf': 'nonexecutable/2025 Lecture 5 - GPUs.pdf'},
    {'num': 6, 'title': 'Kernels & Triton', 'file': 'lecture_06.py'},
    {'num': 7, 'title': 'Parallelism Basics', 'file': None, 'pdf': 'nonexecutable/2025 Lecture 7 - Parallelism basics.pdf'},
    {'num': 8, 'title': 'Parallelism', 'file': 'lecture_08.py'},
    {'num': 9, 'title': 'Scaling Laws', 'file': None, 'pdf': 'nonexecutable/2025 Lecture 9 - Scaling laws basics.pdf'},
    {'num': 10, 'title': 'Inference', 'file': 'lecture_10.py'},
    {'num': 11, 'title': 'Scaling Laws Details', 'file': None, 'pdf': 'nonexecutable/2025 Lecture 11 - Scaling details.pdf'},
    {'num': 12, 'title': 'Evaluation', 'file': 'lecture_12.py'},
    {'num': 13, 'title': 'Data I', 'file': 'lecture_13.py'},
    {'num': 14, 'title': 'Data II', 'file': 'lecture_14.py'},
    {'num': 15, 'title': 'Alignment - SFT/RLHF', 'file': None, 'pdf': 'nonexecutable/2025 Lecture 15 - RLHF Alignment.pdf'},
    {'num': 16, 'title': 'Alignment - RL', 'file': None, 'pdf': 'nonexecutable/2025 Lecture 16 - RLVR.pdf'},
    {'num': 17, 'title': 'Alignment - RL II', 'file': 'lecture_17.py'},
]

ASSIGNMENTS = [
    {'num': 1, 'title': 'Basics', 'dir': 'assignment1-basics'},
    {'num': 2, 'title': 'Systems', 'dir': 'assignment2-systems'},
    {'num': 3, 'title': 'Scaling', 'dir': 'assignment3-scaling'},
    {'num': 4, 'title': 'Data', 'dir': 'assignment4-data'},
    {'num': 5, 'title': 'Alignment & RL', 'dir': 'assignment5-alignment'},
]


@app.route('/')
def index():
    """Home page with course overview."""
    return render_template('index.html', lectures=LECTURES, assignments=ASSIGNMENTS)


@app.route('/lecture/<int:lecture_num>')
def lecture(lecture_num):
    """Display a lecture page."""
    # Find lecture metadata
    lecture_info = next((l for l in LECTURES if l['num'] == lecture_num), None)
    if not lecture_info:
        return "Lecture not found", 404

    # Create a new kernel session for this page
    session_id = kernel_manager.create_session()
    session['kernel_session'] = session_id

    # If it's a Python lecture, parse the content
    if lecture_info.get('file'):
        lecture_path = LECTURES_DIR / lecture_info['file']
        parser = LectureContentParser(lecture_path)
        content = parser.parse()
        code_blocks = extract_code_blocks(lecture_path)
    else:
        # PDF-only lecture
        content = [{'type': 'text', 'content': f"# Lecture {lecture_num}: {lecture_info['title']}"},
                   {'type': 'text', 'content': 'This lecture is available as a PDF. Interactive version coming soon.'}]
        code_blocks = []

    return render_template('lecture.html',
                          lecture_num=lecture_num,
                          lecture_title=lecture_info['title'],
                          content=content,
                          code_blocks=code_blocks,
                          session_id=session_id)


@app.route('/assignment/<int:assignment_num>')
def assignment(assignment_num):
    """Display an assignment page."""
    # Find assignment metadata
    assignment_info = next((a for a in ASSIGNMENTS if a['num'] == assignment_num), None)
    if not assignment_info:
        return "Assignment not found", 404

    # Create a new kernel session for this page
    session_id = kernel_manager.create_session()
    session['kernel_session'] = session_id

    # Load assignment files
    assignment_dir = ASSIGNMENTS_DIR / assignment_info['dir']
    starter_code = load_assignment_files(assignment_dir)

    # Load saved progress if it exists
    save_file = ASSIGNMENT_SAVES_DIR / f"assignment_{assignment_num}.json"
    saved_code = {}
    if save_file.exists():
        with open(save_file, 'r') as f:
            saved_code = json.load(f)

    # Merge saved code with starter code
    for file_name in saved_code:
        if file_name in starter_code:
            starter_code[file_name] = saved_code[file_name]

    return render_template('assignment.html',
                          assignment_num=assignment_num,
                          assignment_title=assignment_info['title'],
                          files=starter_code,
                          session_id=session_id)


@app.route('/api/execute', methods=['POST'])
def execute_code():
    """Execute Python code in the session's kernel."""
    data = request.json
    code = data.get('code', '')
    session_id = data.get('session_id', '')

    if not code:
        return jsonify({'status': 'error', 'error': 'No code provided'}), 400

    if not session_id:
        return jsonify({'status': 'error', 'error': 'No session ID provided'}), 400

    result = kernel_manager.execute_code(session_id, code)
    return jsonify(result)


@app.route('/api/save_assignment', methods=['POST'])
def save_assignment():
    """Save assignment code progress."""
    data = request.json
    assignment_num = data.get('assignment_num')
    files = data.get('files', {})

    if not assignment_num:
        return jsonify({'status': 'error', 'error': 'No assignment number provided'}), 400

    save_file = ASSIGNMENT_SAVES_DIR / f"assignment_{assignment_num}.json"
    with open(save_file, 'w') as f:
        json.dump(files, f, indent=2)

    return jsonify({'status': 'success'})


@app.route('/api/create_session', methods=['POST'])
def create_session_endpoint():
    """Create a new kernel session."""
    session_id = kernel_manager.create_session()
    return jsonify({'session_id': session_id})


@app.route('/api/close_session', methods=['POST'])
def close_session():
    """Close a kernel session."""
    data = request.json
    session_id = data.get('session_id', '')

    if session_id:
        kernel_manager.close_session(session_id)

    return jsonify({'status': 'success'})


def load_assignment_files(assignment_dir: Path) -> dict:
    """Load starter code files from assignment directory."""
    files = {}

    # Find the main package directory (e.g., cs336_basics, cs336_systems)
    package_dirs = [d for d in assignment_dir.iterdir()
                   if d.is_dir() and d.name.startswith('cs336_')]

    if not package_dirs:
        return files

    package_dir = package_dirs[0]

    # Load all Python files
    for py_file in package_dir.glob('*.py'):
        with open(py_file, 'r') as f:
            files[py_file.name] = f.read()

    return files


if __name__ == '__main__':
    app.run(debug=True, port=5000, host='0.0.0.0')
