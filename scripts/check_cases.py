"""Live development acceptance checks. Requires PostgreSQL and Spring, never FastAPI."""
import json
import os
from urllib.request import urlopen
from urllib.error import HTTPError
from database import ROOT, execute, migrate, seed

API = os.environ.get('API_BASE_URL', 'http://localhost:8080')


def get(path, status=200):
    try:
        with urlopen(API + path, timeout=10) as response:
            assert response.status == status, path
            return json.load(response)
    except HTTPError as error:
        assert error.code == status, (path, error.code, status)
        return None


def snapshot():
    # Compare complete fixture tables, including release timestamps, not only counts.
    tables = ['tenants', 'payment_cases', 'payment_events', 'policies', 'case_policies',
              'schema_migrations', 'fixture_releases']
    return execute('\n'.join(
        f"SELECT coalesce(jsonb_agg(to_jsonb(t) ORDER BY to_jsonb(t)::text), '[]'::jsonb) FROM {table} t;"
        for table in tables))


def main():
    migrate()
    seed()
    first = snapshot()
    migrate()
    seed()
    assert snapshot() == first, 'Repeated migration/seed changed stored rows'
    print('PASS: migrations and seed run twice; complete table snapshots identical')
    data = json.loads((ROOT / 'fixtures/v1/dataset.json').read_text())
    expected = json.loads((ROOT / 'fixtures/v1/expected-facts.json').read_text())
    assert len(data['cases']) == len(expected['cases']) == 10
    assert len(data['tenants']) == 2 and len(data['policies']) == 6
    for table, count in [('tenants', 2), ('payment_cases', 10), ('payment_events', 22), ('policies', 6)]:
        value = execute(f"SELECT count(*) = {count} AS exact_count FROM {table};")
        assert '\n t\n' in value, (table, value)
    print('PASS: exactly 2 tenants, 10 cases, 22 event deliveries, 6 policies')
    policies = {f"{p['policyId']}@{p['version']}": p for p in data['policies']}
    fixtures = {(c['tenantId'], c['caseId']): c for c in data['cases']}
    for tenant in data['tenants']:
        tid = tenant['tenantId']
        rows = get(f'/api/cases?tenantId={tid}')
        assert len(rows) == 5
        assert all(c['tenantId'] == tid for c in rows)
        assert [c['caseId'] for c in rows] == sorted(c['caseId'] for c in data['cases'] if c['tenantId'] == tid)
    for example in expected['cases']:
        cid, tid, facts = example['caseId'], example['tenantId'], example['expectedFacts']
        detail = get(f'/api/cases/{cid}?tenantId={tid}')
        c = detail['paymentCase']
        assert c['tenantId'] == tid and c['caseId'] == cid
        for key in ['amountMinor', 'currency', 'paymentStatus']:
            assert c[key] == facts[key], (cid, key)
        events = detail['events']
        assert len(events) == facts['eventCount'], cid
        assert [e['eventId'] for e in events] == facts['orderedEventIds'], cid
        assert events == sorted(events, key=lambda e: (e['occurredAt'], e['receivedAt'], e['eventId']))
        assert {f['code'] for f in detail['flags']} == set(facts['flagCodes']), cid
        source_ids = {e['eventId'] for e in events}
        for p in detail['policies']:
            source_id = f"{p['policyId']}@{p['version']}"
            assert p == policies[source_id]
            assert p['effectiveDate'] <= c['observedAt'][:10]
            source_ids.add(source_id)
        assert source_ids == set(example['relevantSourceIds']), cid
        for flag in detail['flags']:
            assert flag['policySourceId'] in source_ids
            assert set(flag['eventIds']) <= {e['eventId'] for e in events}
        assert c['observedAt'] == fixtures[(tid, cid)]['observedAt']
        print(f"PASS: {tid}/{cid}: ordered events, facts, flags, policy versions and sources")
    get('/api/cases/CASE-NOT-FOUND?tenantId=TENANT-ALPHA', 404)
    get('/api/cases/CASE-001?tenantId=TENANT-BETA', 404)
    get('/api/cases/CASE-006?tenantId=TENANT-ALPHA', 404)
    get('/api/cases', 400)
    get('/api/cases?tenantId=', 400)
    assert get('/api/cases?tenantId=TENANT-UNKNOWN') == []
    assert get('/actuator/health')['status'] == 'UP'
    print('PASS: missing/wrong-tenant case 404; missing/blank tenant 400; unknown tenant empty; health UP')


if __name__ == '__main__':
    main()
