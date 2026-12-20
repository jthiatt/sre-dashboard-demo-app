"""Traces for Splunk APM (or any OpenTelemetry backend), only when OTEL_EXPORTER_OTLP_ENDPOINT is set: one server span
per request. APM turns server spans into the service's request, error and latency metrics.

The rest of the configuration is OpenTelemetry's own environment variables: OTEL_SERVICE_NAME, and
OTEL_RESOURCE_ATTRIBUTES for deployment.environment. Without the endpoint, or without the packages (the test stage),
span() does nothing."""
import contextlib
import os

_tracer = None
if os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT"):
    try:
        from opentelemetry import trace
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor

        provider = TracerProvider(resource=Resource.create())  # reads OTEL_SERVICE_NAME and OTEL_RESOURCE_ATTRIBUTES
        provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
        trace.set_tracer_provider(provider)
        _tracer = trace.get_tracer("sre-dashboard-demo-app")
    except ImportError:
        pass


class _Result:
    status = 200


@contextlib.contextmanager
def span(method, path, traced=True):
    """with span("GET", "/order") as r: ... r.status = 500  -> a server span, an error when the status is 5xx."""
    r = _Result()
    if not _tracer or not traced:
        yield r
        return
    from opentelemetry.trace import SpanKind, Status, StatusCode
    with _tracer.start_as_current_span(f"{method} {path}", kind=SpanKind.SERVER) as s:
        s.set_attribute("http.request.method", method)
        s.set_attribute("url.path", path)
        s.set_attribute("http.route", path)
        yield r
        s.set_attribute("http.response.status_code", r.status)
        if r.status >= 500:
            s.set_status(Status(StatusCode.ERROR))
