import json
import logging
from opentelemetry.sdk.trace import ReadableSpan
from opentelemetry.sdk.trace.export import SpanExporter, SpanExportResult

SKIP_IF_NAME_CONTAINS = ("http send", "http receive")

class StructuredSpanLogger(SpanExporter):
    def __init__(self):
        self._log = logging.getLogger("execution_logger")

    def export(self, spans):
        for span in spans:
            if any(s in span.name for s in SKIP_IF_NAME_CONTAINS):
                continue
            try:
                ctx = span.context
                parent_id = (format(span.parent.span_id, "016x") if span.parent and span.parent.span_id else None)
                start_ns = span.start_time or 0
                end_ns   = span.end_time   or 0
                dur_ms   = round((end_ns - start_ns) / 1_000_000, 3)
                record = {
                    "trace_id":    format(ctx.trace_id, "032x") if ctx else None,
                    "span_id":     format(ctx.span_id,  "016x") if ctx else None,
                    "parent_id":   parent_id,
                    "name":        span.name,
                    "kind":        span.kind.name,
                    "status":      span.status.status_code.name,
                    "duration_ms": dur_ms,
                    "attributes":  dict(span.attributes or {}),
                }
                self._log.info("OTEL_SPAN %s", json.dumps(record))
            except Exception as exc:
                self._log.warning("StructuredSpanLogger failed to serialize span: %s", exc)
        return SpanExportResult.SUCCESS

    def shutdown(self) -> None:
        pass