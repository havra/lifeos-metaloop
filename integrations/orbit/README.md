# Orbit integration (orbit.example.com, vm-app)
- `nginx-location.conf` → inserted into `/etc/nginx/sites-available/orbit` before `location /`. Browser calls `/lifeos-api/*` (same origin, behind Traefik+TinyAuth) → `http://10.0.0.10:8787/api/*`.
- `lifeos-today.js/.css` → appended to `/opt/orbit/current/static/extensions.{js,css}`. Adds a floating **Today** button; panel lists ranked opportunities with Accept / Dismiss / Snooze → `POST /api/feedback`.
- `lifeos-mcp` → `/usr/local/bin/lifeos-mcp`; stdio MCP server with `get_daily_opportunities`, `record_action`, `record_outcome`. Register in Orbit: ask Orbit to `AddMcpServer` with `{"name":"LifeOS","command":"lifeos-mcp"}` and approve.
- Note: Orbit factory releases replace `/opt/orbit/current`; re-apply the static append after a deploy (or upstream it into the Orbit repo).
