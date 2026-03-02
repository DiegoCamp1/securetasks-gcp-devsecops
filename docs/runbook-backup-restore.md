# Backup and Restore Runbook

## Backup

Automated PostgreSQL backups are executed via systemd timer.

Backup script:
- Runs daily
- Uses pg_dump (custom format)
- Stores files in /var/backups/postgres/securetasks
- Retention policy applied (14 days)

Manual backup:

```bash
sudo -u postgres /usr/local/bin/securetasks-pg-backup.sh

Restore Procedure

Create test database:

sudo -u postgres createdb securetasks_restore_test

Restore latest dump:

sudo -u postgres pg_restore -d securetasks_restore_test /var/backups/postgres/securetasks/securetasks_latest.dump

Validate:

sudo -u postgres psql -d securetasks_restore_test -c "\dt"

Validate row counts:

SELECT COUNT(*) FROM users;
SELECT COUNT(*) FROM tasks;
