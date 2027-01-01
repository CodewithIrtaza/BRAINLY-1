-- 002_pg_cron_heartbeat.sql — pg_cron heartbeat to keep Neon dev branch from pausing
-- Schedules `SELECT 1` every 6 hours. Idempotent: unschedules any existing
-- `heartbeat` job before (re)scheduling so the migration is safe to re-run.

CREATE EXTENSION IF NOT EXISTS pg_cron;

DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM cron.job WHERE jobname = 'heartbeat') THEN
        PERFORM cron.unschedule('heartbeat');
    END IF;
END $$;

SELECT cron.schedule(
    'heartbeat',
    'SELECT 1',
    '0 */6 * * *'
);
