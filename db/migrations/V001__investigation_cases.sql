CREATE TABLE fixture_releases (
    version text PRIMARY KEY,
    checksum text NOT NULL,
    loaded_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE tenants (
    tenant_id text PRIMARY KEY,
    name text NOT NULL
);
CREATE TABLE payment_cases (
    tenant_id text REFERENCES tenants NOT NULL,
    case_id text NOT NULL,
    title text NOT NULL,
    amount_minor bigint NOT NULL CHECK (amount_minor >= 0),
    currency text NOT NULL CHECK (currency ~ '^[A-Z]{3}$'),
    payment_status text NOT NULL,
    observed_at timestamptz NOT NULL,
    fixture_version text REFERENCES fixture_releases NOT NULL,
    PRIMARY KEY (tenant_id, case_id)
);
CREATE TABLE payment_events (
    tenant_id text NOT NULL,
    case_id text NOT NULL,
    event_id text NOT NULL,
    provider_event_id text NOT NULL,
    event_type text NOT NULL CHECK (event_type IN ('AUTHORIZED','CAPTURED','SETTLED','REVERSED','FAILED')),
    occurred_at timestamptz NOT NULL,
    received_at timestamptz NOT NULL CHECK (received_at >= occurred_at),
    PRIMARY KEY (tenant_id, case_id, event_id),
    FOREIGN KEY (tenant_id, case_id) REFERENCES payment_cases
);
CREATE INDEX payment_events_timeline ON payment_events(tenant_id, case_id, occurred_at, received_at, event_id);
CREATE TABLE policies (
    policy_id text NOT NULL,
    version integer NOT NULL CHECK (version > 0),
    effective_date date NOT NULL,
    title text NOT NULL,
    body text NOT NULL,
    PRIMARY KEY (policy_id, version)
);
CREATE TABLE case_policies (
    tenant_id text NOT NULL,
    case_id text NOT NULL,
    policy_id text NOT NULL,
    policy_version integer NOT NULL,
    PRIMARY KEY (tenant_id, case_id, policy_id, policy_version),
    FOREIGN KEY (tenant_id, case_id) REFERENCES payment_cases,
    FOREIGN KEY (policy_id, policy_version) REFERENCES policies
);
