// CS336 Interactive - Main JavaScript

/**
 * Run code from a code block
 */
function runCode(button) {
    const container = button.closest('.code-block-container');
    const editor = container.querySelector('.CodeMirror').CodeMirror;
    const code = editor.getValue();
    const outputDiv = container.querySelector('.code-output');
    const outputContent = container.querySelector('.output-content');
    const errorContent = container.querySelector('.error-content');

    // Get session ID
    const sessionId = typeof SESSION_ID !== 'undefined' ? SESSION_ID : '';
    if (!sessionId) {
        alert('No session ID found. Please refresh the page.');
        return;
    }

    // Show output area and set loading state
    outputDiv.style.display = 'block';
    outputContent.textContent = 'Running...';
    errorContent.style.display = 'none';
    button.disabled = true;
    button.textContent = 'Running...';

    // Execute code
    fetch('/api/execute', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            code: code,
            session_id: sessionId
        })
    })
    .then(response => response.json())
    .then(data => {
        button.disabled = false;
        button.textContent = 'Run';

        if (data.status === 'ok') {
            outputContent.textContent = data.output || '(no output)';
            errorContent.style.display = 'none';
        } else {
            outputContent.textContent = data.output || '';
            if (data.error) {
                errorContent.textContent = data.error;
                errorContent.style.display = 'block';
            }
        }
    })
    .catch(error => {
        button.disabled = false;
        button.textContent = 'Run';
        errorContent.textContent = 'Error: ' + error.message;
        errorContent.style.display = 'block';
        outputContent.textContent = '';
    });
}

/**
 * Reset code to original
 */
function resetCode(button) {
    const container = button.closest('.code-block-container');
    const editor = container.querySelector('.CodeMirror').CodeMirror;
    const outputDiv = container.querySelector('.code-output');

    // Get original code from data attribute or textarea
    let originalCode = button.getAttribute('data-original');
    if (!originalCode) {
        const textarea = container.querySelector('.code-editor');
        originalCode = textarea.defaultValue;
    }

    if (originalCode) {
        editor.setValue(originalCode);
    }

    // Hide output
    outputDiv.style.display = 'none';
}

/**
 * Copy code to clipboard
 */
function copyCode(button) {
    const container = button.closest('.code-block-container');
    const editor = container.querySelector('.CodeMirror').CodeMirror;
    const code = editor.getValue();

    navigator.clipboard.writeText(code).then(() => {
        const originalText = button.textContent;
        button.textContent = 'Copied!';
        setTimeout(() => {
            button.textContent = originalText;
        }, 2000);
    }).catch(err => {
        alert('Failed to copy: ' + err);
    });
}

/**
 * Render markdown content
 */
function renderMarkdown(element) {
    // Simple markdown rendering for lecture content
    let html = element.innerHTML;

    // Headers
    html = html.replace(/^## (.+)$/gm, '<h2>$1</h2>');
    html = html.replace(/^### (.+)$/gm, '<h3>$1</h3>');

    // Bold
    html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');

    // Links
    html = html.replace(/\[(.+?)\]\((.+?)\)/g, '<a href="$2">$1</a>');

    // Lists
    html = html.replace(/^- (.+)$/gm, '<li>$1</li>');
    html = html.replace(/(<li>.*<\/li>\n?)+/g, '<ul>$&</ul>');

    element.innerHTML = html;
}

// Process markdown in content-text divs on page load
document.addEventListener('DOMContentLoaded', function() {
    const textDivs = document.querySelectorAll('.content-text');
    textDivs.forEach(renderMarkdown);

    // Set up keyboard shortcuts
    document.addEventListener('keydown', function(e) {
        // Ctrl/Cmd + Enter to run code
        if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
            const focused = document.activeElement;
            if (focused && focused.classList.contains('CodeMirror-code')) {
                const editor = focused.closest('.code-block-container');
                if (editor) {
                    const runButton = editor.querySelector('.btn-run');
                    if (runButton) {
                        runButton.click();
                        e.preventDefault();
                    }
                }
            }
        }
    });
});

// Utility function to escape HTML
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Utility function to format time
function formatTime(seconds) {
    if (seconds < 60) {
        return seconds.toFixed(1) + 's';
    }
    const minutes = Math.floor(seconds / 60);
    const secs = (seconds % 60).toFixed(0);
    return minutes + 'm ' + secs + 's';
}
