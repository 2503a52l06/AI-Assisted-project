import json
import urllib.request
import urllib.error

BASE = 'http://127.0.0.1:8000'

def post_task(description):
    url = BASE + '/api/tasks'
    data = json.dumps({'description': description}).encode('utf-8')
    req = urllib.request.Request(url, data=data, headers={'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as e:
        try:
            body = e.read().decode()
            return {'error': str(e), 'body': body}
        except Exception:
            return {'error': str(e)}
    except Exception as e:
        return {'error': str(e)}


def get_tasks():
    url = BASE + '/api/tasks'
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            return json.load(resp)
    except Exception as e:
        return {'error': str(e)}

if __name__ == '__main__':
    print('POSTing a sample task...')
    r = post_task('Test task from automated run')
    print('POST response:')
    print(json.dumps(r, indent=2, default=str))
    print('\nGET /api/tasks')
    l = get_tasks()
    print(json.dumps(l, indent=2, default=str))
