# Incident Response Runbook

## If API is Down

1. Check service status:

```bash
systemctl status securetasks-api

Check logs:

journalctl -u securetasks-api -n 100

Check Nginx:

systemctl status nginx
tail -n 50 /var/log/nginx/error.log

Check health endpoints:

curl http://127.0.0.1/api/v1/health
curl http://127.0.0.1/api/v1/ready

Restart if necessary:

systemctl restart securetasks-api
