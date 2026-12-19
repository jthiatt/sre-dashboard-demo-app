# sre-dashboard-demo-app

A tiny web app to try **New workload → Git repo** in
[k8s-sre-dashboard](https://github.com/jthiatt/k8s-sre-dashboard). `GET /` says hello (`/?name=you`),
`GET /healthz` says ok, on port 8080.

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
