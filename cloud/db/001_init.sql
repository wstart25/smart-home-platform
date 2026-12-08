CREATE EXTENSION IF NOT EXISTS citext;
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Cloud data model (multi-tenant). Camera passwords and device keys are NEVER stored here: they stay on the hub.

CREATE TABLE organizations (
  id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name        text NOT NULL,
  kind        text NOT NULL CHECK (kind IN ('installer', 'household')),
  created_at  timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE users (
  id             uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  email          citext UNIQUE,
  phone          text UNIQUE,
  display_name   text NOT NULL,
  locale         text NOT NULL DEFAULT 'ar',          -- 'ar' | 'en' | later languages
  password_hash  text,
  created_at     timestamptz NOT NULL DEFAULT now(),
  CHECK (email IS NOT NULL OR phone IS NOT NULL)
);

-- Role inside an organization. owner/admin manage everything; technician sees only assigned homes.
CREATE TABLE memberships (
  organization_id uuid NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
  user_id         uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  role            text NOT NULL CHECK (role IN ('owner', 'admin', 'technician')),
  PRIMARY KEY (organization_id, user_id)
);

CREATE TABLE homes (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id uuid NOT NULL REFERENCES organizations(id) ON DELETE RESTRICT,
  name            text NOT NULL,
  address         text,
  created_at      timestamptz NOT NULL DEFAULT now()
);

-- People who live in a home (end customers), separate from the installer's staff.
CREATE TABLE home_members (
  home_id  uuid NOT NULL REFERENCES homes(id) ON DELETE CASCADE,
  user_id  uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  role     text NOT NULL CHECK (role IN ('owner', 'member', 'guest')),
  PRIMARY KEY (home_id, user_id)
);

-- Which technician can access which home (and until when).
CREATE TABLE technician_assignments (
  home_id     uuid NOT NULL REFERENCES homes(id) ON DELETE CASCADE,
  user_id     uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  expires_at  timestamptz,
  PRIMARY KEY (home_id, user_id)
);

CREATE TABLE hubs (
  id               uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  home_id          uuid UNIQUE REFERENCES homes(id) ON DELETE SET NULL,
  serial           text NOT NULL UNIQUE,
  pairing_code     text,                  -- one-time code printed on the device
  token_hash       text,                  -- hub's credential to the cloud
  api_version      int,
  engine_version   text,
  last_seen_at     timestamptz,
  created_at       timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE push_tokens (
  user_id   uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  token     text NOT NULL,
  platform  text NOT NULL CHECK (platform IN ('android', 'ios', 'windows', 'web')),
  PRIMARY KEY (user_id, token)
);

CREATE TABLE audit_log (
  id          bigserial PRIMARY KEY,
  home_id     uuid REFERENCES homes(id) ON DELETE CASCADE,
  user_id     uuid REFERENCES users(id) ON DELETE SET NULL,
  action      text NOT NULL,              -- e.g. 'command:turn_on', 'technician:assigned'
  details     jsonb NOT NULL DEFAULT '{}',
  created_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX audit_log_home_time ON audit_log (home_id, created_at DESC);
