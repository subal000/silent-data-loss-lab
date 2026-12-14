-- Canonical output: one row per event, whatever source it came from.
CREATE TABLE events (
    event_id     text PRIMARY KEY,          -- '<source>:<source-native id>'
    source       text        NOT NULL,      -- 'a' | 'b' | 'c'
    batch_id     text        NOT NULL,
    occurred_at  timestamptz NOT NULL,
    customer_id  text        NOT NULL,      -- normalised: 'cust-<int>'
    amount_npr   numeric(14,2) NOT NULL,
    region       text,                      -- only source C reports it
    loaded_at    timestamptz NOT NULL DEFAULT now()
);

-- Records the normaliser could not map. Nothing is dropped silently here.
CREATE TABLE rejects (
    id         bigserial PRIMARY KEY,
    source     text NOT NULL,
    batch_id   text,
    reason     text NOT NULL,
    payload    jsonb NOT NULL,
    seen_at    timestamptz NOT NULL DEFAULT now()
);

-- What each source says it sent. Sources A and B publish one per batch.
CREATE TABLE manifests (
    source    text NOT NULL,
    batch_id  text NOT NULL,
    expected  integer NOT NULL,
    PRIMARY KEY (source, batch_id)
);
