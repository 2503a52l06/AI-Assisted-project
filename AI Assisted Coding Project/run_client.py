from fastapi.testclient import TestClient
import main
import json

client = TestClient(main.app)

print('Calling POST /api/tasks')
resp = client.post('/api/tasks', json={'description': 'Test task from TestClient'})
print('Status code:', resp.status_code)
try:
    print('Response JSON:', json.dumps(resp.json(), indent=2, default=str))
except Exception as e:
    print('Failed to decode JSON:', e)

print('\nCalling GET /api/tasks')
resp2 = client.get('/api/tasks')
print('Status code:', resp2.status_code)
try:
    print('Response JSON:', json.dumps(resp2.json(), indent=2, default=str))
except Exception as e:
    print('Failed to decode JSON:', e)
