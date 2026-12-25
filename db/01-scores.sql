CREATE TABLE IF NOT EXISTS scores (
  seq bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  transaction_id text UNIQUE NOT NULL,
  score double precision NOT NULL CHECK (score BETWEEN 0 AND 1),
  fraud_flag smallint NOT NULL CHECK (fraud_flag IN (0,1)),
  received_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE INDEX IF NOT EXISTS recent_fraud ON scores (seq DESC) WHERE fraud_flag=1;
