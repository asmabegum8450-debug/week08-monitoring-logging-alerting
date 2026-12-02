# Week 08 – Observability

Browser → Flask → JSON stdout → Docker log collector (`docker compose logs`)

Flask /metrics → Prometheus (5s scrape) → RED graphs and alert engine

## Run
Requires Docker with Compose. Run `docker compose up -d --build`.
- App: http://localhost:8000
- Metrics: http://localhost:8000/metrics
- Targets: http://localhost:9090/targets
- Alerts: http://localhost:9090/alerts
- Graphs: http://localhost:9090/query

Run `docker compose logs -f app` in another terminal. Invoke fast, slow and error endpoints. For synthetic load run `for i in {1..100}; do curl -s -o /dev/null http://localhost:8000/api/error; sleep 1; done` in Bash or Zsh. Observe PENDING then FIRING. Prometheus evaluates a one-minute error-rate window with a 30-second hold and minimum traffic guard. No external notification receiver is configured; alert state is visible in Prometheus.

## RED queries
- Rate: `sum(rate(http_requests_total[1m]))`
- Error rate: `sum(rate(http_requests_total{status=~"5.."}[1m])) / sum(rate(http_requests_total[1m]))`
- p95: `histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[1m])))` (replace 0.95 with 0.50 or 0.99 for other percentiles).

## AI disclosure and audit
Tool: ChatGPT. Actual request: "now do this quickly ?" with the attached Week 08 Telemetry, Observability Pipelines, and Actionable Alerting assignment, including its sample SRE prompt and requirements.
AI generated the initial implementation and documentation. Audit: request IDs and raw paths are retained in JSON logs but excluded from metric labels. Route templates and an unmatched fallback bound route cardinality. Histogram buckets replace average-only latency. Alerting uses sustained user-visible 5xx errors, not CPU spikes. The minimum traffic guard reduces low-volume noise. The generated draft already incorporates these safeguards; no separate manual correction has yet been verified. Review these choices yourself before recording.

## QA checklist (complete after local verification)
- [ ] Fast and slow endpoints return 200; error returns 500.
- [ ] JSON logs have distinct correlation IDs and error stack trace.
- [ ] /metrics exposes HELP, TYPE, counters, histogram and gauge.
- [ ] Prometheus target is UP.
- [ ] Alert transitions INACTIVE → PENDING → FIRING under synthetic load.
- [ ] Browser DevTools Network shows correct HTTP statuses.
- [ ] Prometheus RED graphs show incident.

Stop with `docker compose down`.
