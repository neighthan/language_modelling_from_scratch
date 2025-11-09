"""Test the API endpoints"""

import requests
import json

BASE_URL = "http://localhost:5000"

def test_create_session():
    """Test session creation"""
    print("Testing session creation...")
    response = requests.post(f"{BASE_URL}/api/create_session")
    data = response.json()
    print(f"Session created: {data['session_id']}")
    return data['session_id']

def test_execute_code(session_id):
    """Test code execution"""
    print("\nTesting code execution...")

    # Test 1: Simple print
    print("\n1. Testing simple print:")
    code = "print('Hello from CS336!')"
    response = requests.post(f"{BASE_URL}/api/execute", json={
        'session_id': session_id,
        'code': code
    })
    result = response.json()
    print(f"Status: {result['status']}")
    print(f"Output: {result['output']}")

    # Test 2: Math computation
    print("\n2. Testing computation:")
    code = "x = 2 + 2\nprint(f'2 + 2 = {x}')"
    response = requests.post(f"{BASE_URL}/api/execute", json={
        'session_id': session_id,
        'code': code
    })
    result = response.json()
    print(f"Status: {result['status']}")
    print(f"Output: {result['output']}")

    # Test 3: Session persistence
    print("\n3. Testing session persistence (using x from previous execution):")
    code = "print(f'x is still {x}')"
    response = requests.post(f"{BASE_URL}/api/execute", json={
        'session_id': session_id,
        'code': code
    })
    result = response.json()
    print(f"Status: {result['status']}")
    print(f"Output: {result['output']}")

    # Test 4: Import and use numpy
    print("\n4. Testing numpy:")
    code = "import numpy as np\nprint(f'NumPy version: {np.__version__}')\nprint(f'Random array: {np.random.rand(3)}')"
    response = requests.post(f"{BASE_URL}/api/execute", json={
        'session_id': session_id,
        'code': code
    })
    result = response.json()
    print(f"Status: {result['status']}")
    print(f"Output: {result['output']}")

    # Test 5: PyTorch
    print("\n5. Testing PyTorch:")
    code = "import torch\nprint(f'PyTorch version: {torch.__version__}')\nprint(f'CUDA available: {torch.cuda.is_available()}')\ntensor = torch.randn(2, 3)\nprint(f'Random tensor:\\n{tensor}')"
    response = requests.post(f"{BASE_URL}/api/execute", json={
        'session_id': session_id,
        'code': code
    })
    result = response.json()
    print(f"Status: {result['status']}")
    print(f"Output: {result['output']}")

def test_close_session(session_id):
    """Test closing a session"""
    print("\n\nClosing session...")
    response = requests.post(f"{BASE_URL}/api/close_session", json={
        'session_id': session_id
    })
    result = response.json()
    print(f"Result: {result['status']}")

if __name__ == "__main__":
    print("=" * 60)
    print("CS336 Interactive API Tests")
    print("=" * 60)

    try:
        session_id = test_create_session()
        test_execute_code(session_id)
        test_close_session(session_id)

        print("\n" + "=" * 60)
        print("All tests completed successfully!")
        print("=" * 60)
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
