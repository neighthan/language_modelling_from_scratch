"""
Manages IPython kernel sessions for code execution.
Each page gets its own kernel that persists for the session.
"""

import uuid
import time
from typing import Dict, Any
from jupyter_client import KernelManager
import queue


class SessionKernelManager:
    """Manages IPython kernels for different user sessions."""

    def __init__(self):
        self.kernels: Dict[str, Dict[str, Any]] = {}
        self.cleanup_interval = 3600  # Clean up idle sessions after 1 hour

    def create_session(self) -> str:
        """Create a new kernel session and return session ID."""
        session_id = str(uuid.uuid4())

        # Create a new kernel
        km = KernelManager()
        km.start_kernel()
        kc = km.client()
        kc.start_channels()

        # Wait for kernel to be ready
        try:
            kc.wait_for_ready(timeout=30)
        except RuntimeError:
            km.shutdown_kernel()
            raise RuntimeError("Kernel failed to start")

        self.kernels[session_id] = {
            'manager': km,
            'client': kc,
            'created': time.time(),
            'last_used': time.time()
        }

        return session_id

    def execute_code(self, session_id: str, code: str, timeout: int = 30) -> Dict[str, Any]:
        """
        Execute code in the specified session's kernel.

        Returns:
            Dict with 'status', 'output', and 'error' keys
        """
        if session_id not in self.kernels:
            return {
                'status': 'error',
                'output': '',
                'error': 'Session not found. Please refresh the page.'
            }

        kernel_info = self.kernels[session_id]
        kc = kernel_info['client']
        kernel_info['last_used'] = time.time()

        # Execute the code
        msg_id = kc.execute(code)

        output_lines = []
        error_lines = []

        try:
            # Collect all output
            while True:
                try:
                    msg = kc.get_iopub_msg(timeout=timeout)
                    msg_type = msg['msg_type']
                    content = msg['content']

                    if msg_type == 'stream':
                        output_lines.append(content['text'])
                    elif msg_type == 'execute_result':
                        data = content['data']
                        if 'text/plain' in data:
                            output_lines.append(data['text/plain'])
                    elif msg_type == 'display_data':
                        data = content['data']
                        if 'text/plain' in data:
                            output_lines.append(data['text/plain'])
                        # Handle images if needed
                        if 'image/png' in data:
                            output_lines.append('[Image output]')
                    elif msg_type == 'error':
                        error_lines.append(content['ename'] + ': ' + content['evalue'])
                        error_lines.extend(content['traceback'])
                    elif msg_type == 'status' and content['execution_state'] == 'idle':
                        break

                except queue.Empty:
                    break

            # Get the execution reply
            reply = kc.get_shell_msg(timeout=timeout)
            status = reply['content']['status']

            return {
                'status': status,
                'output': ''.join(output_lines),
                'error': '\n'.join(error_lines) if error_lines else ''
            }

        except Exception as e:
            return {
                'status': 'error',
                'output': '',
                'error': f'Execution error: {str(e)}'
            }

    def close_session(self, session_id: str):
        """Close a kernel session and clean up resources."""
        if session_id in self.kernels:
            kernel_info = self.kernels[session_id]
            kernel_info['client'].stop_channels()
            kernel_info['manager'].shutdown_kernel(now=True)
            del self.kernels[session_id]

    def cleanup_idle_sessions(self):
        """Remove sessions that have been idle for too long."""
        current_time = time.time()
        sessions_to_remove = []

        for session_id, kernel_info in self.kernels.items():
            if current_time - kernel_info['last_used'] > self.cleanup_interval:
                sessions_to_remove.append(session_id)

        for session_id in sessions_to_remove:
            self.close_session(session_id)

        return len(sessions_to_remove)


# Global kernel manager instance
kernel_manager = SessionKernelManager()
