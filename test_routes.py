import sys
sys.path.insert(0, r'E:\project-workspace\tol-frontend')
from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
print("All routes:")
for route in app.routes:
    path = getattr(route, 'path', '?')
    methods = getattr(route, 'methods', '?')
    print(f"  {path} - {methods}")