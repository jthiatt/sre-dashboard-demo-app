# sre-dashboard-demo-app

A tiny web app to try **New workload → Git repo** in
[k8s-sre-dashboard](https://github.com/jthiatt/k8s-sre-dashboard). `GET /` says hello (`/?name=you`),
`GET /healthz` says ok, on port 8080.

`GET /order` stands in for real work, for trying the dashboard's SLOs: `?fail=1` makes it fail with a 500, and
`?ms=300` makes it take 300 ms (at most 5 s).

## Traces for Splunk APM

Set `OTEL_EXPORTER_OTLP_ENDPOINT` and the app sends one server span per request (not `/healthz`), which Splunk APM
turns into the service's request, error and latency metrics. The rest is OpenTelemetry's usual environment:

```yaml
env:
  - name: NODE_IP
    valueFrom: {fieldRef: {fieldPath: status.hostIP}}
  - {name: OTEL_EXPORTER_OTLP_ENDPOINT, value: "http://$(NODE_IP):4318"}  # the Splunk OTel Collector agent on the node
  - {name: OTEL_SERVICE_NAME, value: demo-app}
  - {name: OTEL_RESOURCE_ATTRIBUTES, value: deployment.environment=lab}
```

Without the endpoint the app runs as before, and the tests don't need the OpenTelemetry packages.

## What makes a repo deployable from the dashboard

1. A `Dockerfile` (or `Containerfile`) at the root.
2. A stage named **`test`** that runs the unit tests:

   ```dockerfile
   FROM base AS test
   COPY tests/ tests/
   RUN python -m unittest discover -s tests -v
   ```

3. Unit test files in the repo (`test_*.py`, `*_test.go`, `*.test.ts`, `*Test.java`, ...).

The dashboard checks all three before it builds. The build runs the `test` stage first. If any test fails, there's
no image and nothing is deployed.

## Branches

| Branch | What happens |
|---|---|
| `main` | tests pass, the image is built and the workload created |
| `failing-test` | the build runs the tests, one fails, nothing is deployed |
| `no-tests` | refused before anything runs: no `test` stage, no test files |

## Run it locally

```sh
python -m unittest discover -s tests -v
python app.py   # http://localhost:8080/?name=you
```
