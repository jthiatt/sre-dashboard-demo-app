FROM python:3.13-slim AS base
WORKDIR /app
COPY greeting.py app.py ./

# The unit tests. The SRE dashboard builds this stage first and deploys nothing if it fails.
FROM base AS test
COPY tests/ tests/
RUN python -m unittest discover -s tests -v

# The image that runs: no tests in it.
FROM base
USER 10001
EXPOSE 8080
CMD ["python", "app.py"]
