"""Local PostgreSQL migrations/fixtures via Compose's psql; Python standard library only."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def quote(value):
    return "'" + str(value).replace("'", "''") + "'"


def execute(sql, tuples_only=False):
    psql_options = '-X -v ON_ERROR_STOP=1' + (' -A -t' if tuples_only else '')
    result = subprocess.run(
        ['docker', 'compose', 'exec', '-T', 'postgres', 'sh', '-c',
         f'exec psql {psql_options} -U "$POSTGRES_USER" -d "$POSTGRES_DB"'],
        input=sql, text=True, cwd=ROOT, capture_output=True,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip())
    return result.stdout


def guarded(version, checksum, table, body, key_column='version'):
    # Both repeat runs and concurrent runs are safe; editing an applied version fails.
    return fr"""
BEGIN;
SET standard_conforming_strings = on;
SELECT pg_advisory_xact_lock(740610);
CREATE TABLE IF NOT EXISTS schema_migrations (
    version text PRIMARY KEY, checksum text NOT NULL, applied_at timestamptz NOT NULL DEFAULT now()
);
DO $guard$
BEGIN
    IF EXISTS (SELECT 1 FROM {table} WHERE {key_column}={quote(version)} AND checksum<>{quote(checksum)}) THEN
        RAISE EXCEPTION 'Applied version checksum changed; create a new version';
    END IF;
END $guard$;
SELECT NOT EXISTS (SELECT 1 FROM {table} WHERE {key_column}={quote(version)}) AS apply_version \gset
\if :apply_version
{body}
\endif
COMMIT;
"""


def migrate():
    for path in sorted((ROOT / 'db/migrations').glob('V*.sql')):
        data = path.read_bytes()
        checksum = hashlib.sha256(data).hexdigest()
        body = data.decode() + f"\nINSERT INTO schema_migrations(version,checksum) VALUES ({quote(path.name)},{quote(checksum)});"
        execute(guarded(path.name, checksum, 'schema_migrations', body))
        print('Migration verified:', path.name)


def seed():
    path = ROOT / 'fixtures/v1/dataset.json'
    raw = path.read_bytes()
    data = json.loads(raw)
    sql = []

    def insert(table, columns, values):
        sql.append(f"INSERT INTO {table} ({columns}) VALUES ({','.join(quote(v) for v in values)});")

    checksum = hashlib.sha256(raw).hexdigest()
    insert('fixture_releases', 'version,checksum', [data['version'], checksum])
    for t in data['tenants']:
        insert('tenants', 'tenant_id,name', [t['tenantId'], t['name']])
    for p in data['policies']:
        insert('policies', 'policy_id,version,effective_date,title,body',
               [p[k] for k in ['policyId', 'version', 'effectiveDate', 'title', 'body']])
    for c in data['cases']:
        insert('payment_cases', 'tenant_id,case_id,title,amount_minor,currency,payment_status,observed_at,fixture_version',
               [c[k] for k in ['tenantId', 'caseId', 'title', 'amountMinor', 'currency', 'paymentStatus', 'observedAt']] + [data['version']])
        for e in c['events']:
            insert('payment_events', 'tenant_id,case_id,event_id,provider_event_id,event_type,occurred_at,received_at',
                   [c['tenantId'], c['caseId']] + [e[k] for k in ['eventId', 'providerEventId', 'eventType', 'occurredAt', 'receivedAt']])
        for ref in c['policyRefs']:
            insert('case_policies', 'tenant_id,case_id,policy_id,policy_version',
                   [c['tenantId'], c['caseId'], ref['policyId'], ref['version']])
    execute(guarded(data['version'], checksum, 'fixture_releases', '\n'.join(sql)))
    print('Fixture release verified:', data['version'])


if __name__ == '__main__':
    if sys.argv[1:] == ['migrate']:
        migrate()
    elif sys.argv[1:] == ['seed']:
        seed()
    else:
        sys.exit('Usage: python3 scripts/database.py migrate|seed')
