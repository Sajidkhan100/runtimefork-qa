# Verification (2027-01-01)

- Fresh isolated Python 3.12 virtual environment without installing external dependencies: 21/21 unittest checks passed in 0.647 s (15 retrieval and validation checks; six live HTTP route tests).
- Independently started actual application module via CLI; /health returned 11,678 symbols, GET / returned the UI, POST /api/answer returned removed-module evidence, citations, and version matrix for distutils on 3.12. No HTTP failure in smoke checks.
- Recomputed holdout evaluation from frozen actual runtime probes; output matched committed result exactly.
- Data inspection: all index entries matched identifier-only character patterns; evidence paths were relative official library paths. Secret-pattern sweep (AWS/GitHub/OpenAI token patterns and private-key headers) yielded no credential matches. No user data, telemetry, or model files.
- Linux-only execution completed here. Windows instructions and Windows HTTP tests are in CI but Windows runner not locally available. Dockerfile and container smoke CI supplied; no local Docker CLI available. Browser visual interaction not exercised; HTML served and API exercised.
- Before release, execute the GitHub Actions matrix and Docker health job and verify successful status. Keep draft if any release gate fails.

## Published CI verification

GitHub Actions [run 53086831697](https://github.com/Sajidkhan100/runtimefork-qa/actions/runs/53086831697) passed for code commit `fe55cc29bc93a403a28ec3da518f46dd9c2f739a`: Windows and Ubuntu test/evaluation jobs, Docker image build, and live container health. The initial run's Docker smoke test received a transient connection reset; the health check was corrected to retry startup errors. No retrieval logic or benchmark labels changed.
