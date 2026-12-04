import json

from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import (Reporter, Issue, CriticalIssue, LowPriorityIssue,
                     VALID_STATUSES)

ISSUES_FILE = settings.BASE_DIR / 'issues.json'
REPORTERS_FILE = settings.BASE_DIR / 'reporters.json'


# ---------- JSON file helpers ----------
def read_json(path):
    if not path.exists():
        return []
    with open(path, 'r') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def write_json(path, records):
    with open(path, 'w') as f:
        json.dump(records, f, indent=2)


def parse_body(request):
    """Return (data, error_response)."""
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None, JsonResponse({'error': 'Invalid JSON body'}, status=400)
    if not isinstance(data, dict):
        return None, JsonResponse({'error': 'JSON body must be an object'}, status=400)
    return data, None


def missing_fields(data, required):
    return [f for f in required if f not in data]


# ---------- Reporters ----------
@csrf_exempt
def reporters(request):
    if request.method == 'POST':
        return create_reporter(request)
    if request.method == 'GET':
        return get_reporters(request)
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def create_reporter(request):
    data, err = parse_body(request)
    if err:
        return err
    missing = missing_fields(data, ['id', 'name', 'email', 'team'])
    if missing:
        return JsonResponse({'error': f"Missing fields: {', '.join(missing)}"}, status=400)

    reporter = Reporter(data['id'], data['name'], data['email'], data['team'])
    try:
        reporter.validate()
    except ValueError as e:
        return JsonResponse({'error': str(e)}, status=400)

    records = read_json(REPORTERS_FILE)
    if any(r['id'] == reporter.id for r in records):
        return JsonResponse({'error': 'Reporter ID already exists'}, status=400)
    records.append(reporter.to_dict())
    write_json(REPORTERS_FILE, records)
    return JsonResponse(reporter.to_dict(), status=201)


def get_reporters(request):
    records = read_json(REPORTERS_FILE)
    reporter_id = request.GET.get('id')
    if reporter_id is not None:
        try:
            reporter_id = int(reporter_id)
        except ValueError:
            return JsonResponse({'error': 'id must be an integer'}, status=400)
        for r in records:
            if r['id'] == reporter_id:
                return JsonResponse(r, status=200)
        return JsonResponse({'error': 'Reporter not found'}, status=404)
    return JsonResponse(records, safe=False, status=200)


# ---------- Issues ----------
@csrf_exempt
def issues(request):
    if request.method == 'POST':
        return create_issue(request)
    if request.method == 'GET':
        return get_issues(request)
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def create_issue(request):
    data, err = parse_body(request)
    if err:
        return err
    missing = missing_fields(
        data, ['id', 'title', 'description', 'status', 'priority', 'reporter_id'])
    if missing:
        return JsonResponse({'error': f"Missing fields: {', '.join(missing)}"}, status=400)

    args = (data['id'], data['title'], data['description'],
            data['status'], data['priority'], data['reporter_id'])
    if data['priority'] == 'critical':
        issue = CriticalIssue(*args)
    elif data['priority'] == 'low':
        issue = LowPriorityIssue(*args)
    else:
        issue = Issue(*args)

    try:
        issue.validate()
    except ValueError as e:
        return JsonResponse({'error': str(e)}, status=400)

    if not any(r['id'] == issue.reporter_id for r in read_json(REPORTERS_FILE)):
        return JsonResponse({'error': 'Reporter not found'}, status=400)

    records = read_json(ISSUES_FILE)
    if any(i['id'] == issue.id for i in records):
        return JsonResponse({'error': 'Issue ID already exists'}, status=400)
    records.append(issue.to_dict())
    write_json(ISSUES_FILE, records)

    response_data = issue.to_dict()
    response_data['message'] = issue.describe()
    return JsonResponse(response_data, status=201)


def get_issues(request):
    records = read_json(ISSUES_FILE)

    issue_id = request.GET.get('id')
    if issue_id is not None:
        try:
            issue_id = int(issue_id)
        except ValueError:
            return JsonResponse({'error': 'id must be an integer'}, status=400)
        for issue in records:
            if issue['id'] == issue_id:
                return JsonResponse(issue, status=200)
        return JsonResponse({'error': 'Issue not found'}, status=404)

    status = request.GET.get('status')
    if status is not None:
        if status not in VALID_STATUSES:
            return JsonResponse(
                {'error': f"Status must be one of: {', '.join(VALID_STATUSES)}"},
                status=400)
        records = [i for i in records if i['status'] == status]

    return JsonResponse(records, safe=False, status=200)
