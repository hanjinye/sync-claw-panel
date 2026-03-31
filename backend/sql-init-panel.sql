CREATE SCHEMA IF NOT EXISTS sync_claw_cloud;

CREATE TABLE IF NOT EXISTS sync_claw_cloud.panel_users (
  id serial PRIMARY KEY,
  username varchar(64) NOT NULL UNIQUE,
  password_hash varchar(255) NOT NULL,
  account_id varchar(255) NOT NULL UNIQUE,
  display_name varchar(128) NOT NULL,
  is_active boolean NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS sync_claw_cloud.panel_admin_users (
  id serial PRIMARY KEY,
  username varchar(64) NOT NULL UNIQUE,
  password_hash varchar(255) NOT NULL,
  display_name varchar(128) NOT NULL,
  is_active boolean NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS panel_users_account_id_idx
  ON sync_claw_cloud.panel_users (account_id);

CREATE INDEX IF NOT EXISTS panel_users_username_idx
  ON sync_claw_cloud.panel_users (username);

CREATE INDEX IF NOT EXISTS panel_admin_users_username_idx
  ON sync_claw_cloud.panel_admin_users (username);
