"""
Parses lecture Python files to extract content for web display.
"""

import ast
import re
from typing import List, Dict, Any
from pathlib import Path


class LectureContentParser:
    """Parses lecture Python files to extract structured content."""

    def __init__(self, lecture_file_path: Path):
        self.file_path = lecture_file_path
        self.content: List[Dict[str, Any]] = []

    def parse(self) -> List[Dict[str, Any]]:
        """Parse the lecture file and return structured content."""
        with open(self.file_path, 'r') as f:
            source = f.read()

        # Parse the AST
        tree = ast.parse(source)

        # Extract content from function definitions
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                # Skip if it's a class method
                if any(isinstance(parent, ast.ClassDef) for parent in ast.walk(tree)):
                    continue
                self._extract_function_content(node, source)

        return self.content

    def _extract_function_content(self, func_node: ast.FunctionDef, source: str):
        """Extract content from a function definition."""
        for stmt in func_node.body:
            if isinstance(stmt, ast.Expr):
                self._extract_expr_content(stmt.value, source)
            elif isinstance(stmt, ast.Assign):
                # Handle variable assignments that might be code examples
                self._extract_assignment(stmt, source)

    def _extract_expr_content(self, expr, source: str):
        """Extract content from expression statements."""
        if isinstance(expr, ast.Call):
            # Check if it's a content function call (text, image, link, etc.)
            if isinstance(expr.func, ast.Name):
                func_name = expr.func.id
                if func_name == 'text':
                    self._extract_text_call(expr)
                elif func_name == 'image':
                    self._extract_image_call(expr)
                elif func_name == 'link':
                    self._extract_link_call(expr)

    def _extract_text_call(self, call_node: ast.Call):
        """Extract text content from text() calls."""
        if call_node.args:
            arg = call_node.args[0]
            if isinstance(arg, ast.Constant):
                text = arg.value
                self.content.append({
                    'type': 'text',
                    'content': text
                })

    def _extract_image_call(self, call_node: ast.Call):
        """Extract image from image() calls."""
        if call_node.args:
            arg = call_node.args[0]
            if isinstance(arg, ast.Constant):
                image_path = arg.value
                # Extract width if provided
                width = None
                for keyword in call_node.keywords:
                    if keyword.arg == 'width' and isinstance(keyword.value, ast.Constant):
                        width = keyword.value.value

                self.content.append({
                    'type': 'image',
                    'src': image_path,
                    'width': width
                })

    def _extract_link_call(self, call_node: ast.Call):
        """Extract link from link() calls."""
        url = None
        title = None

        # Check for positional argument (reference object or URL)
        if call_node.args:
            arg = call_node.args[0]
            if isinstance(arg, ast.Constant):
                url = arg.value

        # Check for keyword arguments
        for keyword in call_node.keywords:
            if keyword.arg == 'url' and isinstance(keyword.value, ast.Constant):
                url = keyword.value.value
            elif keyword.arg == 'title' and isinstance(keyword.value, ast.Constant):
                title = keyword.value.value

        if url:
            self.content.append({
                'type': 'link',
                'url': url,
                'title': title or url
            })

    def _extract_assignment(self, assign_node: ast.Assign, source: str):
        """Extract code from assignments."""
        # Get the source code for this assignment
        try:
            code = ast.get_source_segment(source, assign_node)
            if code and len(code) > 10:  # Only include substantial code
                # Check if there's an @inspect comment
                line_num = assign_node.lineno
                lines = source.split('\n')
                if line_num <= len(lines):
                    line = lines[line_num - 1]
                    if '@inspect' in line or '# @inspect' in line:
                        self.content.append({
                            'type': 'code',
                            'content': code,
                            'executable': True
                        })
        except Exception:
            pass


def extract_code_blocks(lecture_file_path: Path) -> List[Dict[str, str]]:
    """
    Extract executable code blocks from lecture files.
    Returns list of dicts with 'code' and 'description' keys.
    """
    with open(lecture_file_path, 'r') as f:
        source = f.read()

    code_blocks = []
    tree = ast.parse(source)

    # Find assignments with @inspect comments
    lines = source.split('\n')
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            line_num = node.lineno
            if line_num <= len(lines):
                line = lines[line_num - 1]
                if '@inspect' in line:
                    code = ast.get_source_segment(source, node)
                    if code:
                        # Extract variable name for description
                        if node.targets and isinstance(node.targets[0], ast.Name):
                            var_name = node.targets[0].id
                            description = f"Compute {var_name}"
                        else:
                            description = "Execute code"

                        code_blocks.append({
                            'code': code,
                            'description': description
                        })

    return code_blocks
