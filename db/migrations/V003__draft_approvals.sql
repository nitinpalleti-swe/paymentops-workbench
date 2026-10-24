CREATE TABLE investigation_drafts (
  draft_id uuid PRIMARY KEY,
  tenant_id text NOT NULL,
  case_id text NOT NULL,
  author_id text NOT NULL,
  note text NOT NULL CHECK (length(note) BETWEEN 1 AND 2000),
  version integer NOT NULL CHECK (version > 0),
  review_status text NOT NULL CHECK (review_status IN ('DRAFT','APPROVED')),
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (tenant_id, case_id),
  FOREIGN KEY (tenant_id, case_id) REFERENCES payment_cases
);
CREATE TABLE investigation_approval_events (
  event_id bigserial PRIMARY KEY,
  draft_id uuid NOT NULL UNIQUE REFERENCES investigation_drafts,
  tenant_id text NOT NULL,
  case_id text NOT NULL,
  reviewer_id text NOT NULL,
  approved_version integer NOT NULL,
  approved_at timestamptz NOT NULL DEFAULT now(),
  FOREIGN KEY (tenant_id, case_id) REFERENCES payment_cases
);
