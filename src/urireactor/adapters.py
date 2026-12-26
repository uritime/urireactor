"""Harnesses for URI Bus, Planfile, Taskinity and the capability binding of tellmesh/uricontrol (docs/SPEC.md)."""

import re

_TASKINITY_READ_TOOLS = frozenset({"list_tickets", "get_ticket", "read_receipt"})
_TASKINITY_EXECUTE_TOOLS = frozenset({"propose_priority", "record_gap"})
_TASKINITY_REFUSED_STATUSES = frozenset({400, 401, 403, 404, 405, 409, 412, 415, 422, 501})
_TASKINITY_ERROR_CODE = re.compile(r"[A-Za-z0-9._:-]{1,64}")


def bus_harness(bus, actor, roles):
    """Call ``plan["uri"]`` through URI Bus with the event id as the idempotency key.

    Only success is a clear answer. The bus says ``failed`` also when the handler raised after its effect, and
    ``FORBIDDEN`` or ``NO_HANDLER`` can come from a nested call of a handler that already acted.
    """
    def harness(plan, key):
        receipt = bus.call(plan["uri"], plan["payload"], actor=actor, roles=tuple(roles), idempotency_key=key)
        return {"status": "done" if receipt["status"] == "succeeded" else "unclear", "result": receipt.get("result")}
    return harness


def binding_harness(registry):
    """Call a ``CapabilityBindingRegistry``. The reactor has already checked the policy and the grant."""
    def harness(plan, _key):
        if "mode" in plan["payload"]:  # the registry would hand this mode to the handler instead of the granted one
            return {"status": "failed", "result": {"reason": "the payload must not set the mode"}}
        receipt = registry.invoke(plan["uri"], mode=plan["mode"], payload=plan["payload"],
                                  grants={plan["uri"]: {plan["mode"]}}, policy_allowed=True)
        if receipt["executed"] is True and receipt["status"] == "ok":
            return {"status": "done", "result": receipt["result"]}
        if receipt["executed"] is False:
            return {"status": "failed", "result": {"reason": receipt["reason"]}}
        return {"status": "unclear", "result": None}
    return harness


def planfile_harness(planfile, admit):
    """Hand the payload to Planfile as one ``planfile.ticket-proposal.v1`` that waits for a review.

    ``admit`` is ``planfile.proposals.admit``. Planfile and Koru choose the queue and the executor.
    """
    def harness(plan, _key):
        if plan["mode"] != "execute":  # a new ticket is an effect
            return {"status": "failed", "result": {"reason": "a proposal needs the mode execute"}}
        (receipt,) = admit(planfile, [plan["payload"]])["receipts"]
        return {"status": "done", "result": {"ticket": receipt["ticket_id"], "created": receipt["created"]}}
    return harness


def _valid_revision(value):
    return (type(value) is int) or (isinstance(value, str) and bool(value.strip()))


def _taskinity_error_detail(error):
    status = getattr(error, "status", None)
    if type(status) is not int:
        status = None
    code = getattr(error, "error", None)
    if not (isinstance(code, str) and _TASKINITY_ERROR_CODE.fullmatch(code)):
        code = None
    return {"status": status, "error": code, "reason": type(error).__name__}


def taskinity_harness(call_tool):
    """Call one of the five Taskinity agent operations (``taskinity.agent_tools``) without shell execution.

    ``call_tool(tool, arguments)`` matches ``AgentMCPServer.call_tool`` or ``call_agent_tool`` bound to a client.
    The reactor has already checked policy, route and grant. Read operations require ``mode == "read"`` and
    bounded write operations (``propose_priority``, ``record_gap``) require ``mode == "execute"``.
    ``propose_priority`` must include ``expected_revision`` for CAS. HTTP 429 reports ``again``; explicit
    pre-effect rejections report ``failed``; timeouts, 5xx, malformed responses and unexpected errors stay
    ``unclear`` so an ``execute`` event becomes ``unknown`` without retry. Exception messages are omitted so
    credentials cannot leak into reaction records.
    """
    def harness(plan, _key):
        payload = plan["payload"]
        if not isinstance(payload, dict) or set(payload) != {"tool", "arguments"}:
            return {"status": "failed", "result": {"reason": "payload must contain only tool and arguments"}}
        tool, arguments = payload["tool"], payload["arguments"]
        if not isinstance(tool, str) or not isinstance(arguments, dict):
            return {"status": "failed", "result": {"reason": "tool must be text and arguments must be a mapping"}}
        allowed = _TASKINITY_READ_TOOLS if plan["mode"] == "read" else (
            _TASKINITY_EXECUTE_TOOLS if plan["mode"] == "execute" else frozenset())
        if tool not in allowed:
            return {"status": "failed", "result": {"reason": "tool is not allowed for this mode"}}
        if tool == "propose_priority" and not _valid_revision(arguments.get("expected_revision")):
            return {"status": "failed", "result": {"reason": "propose_priority requires expected_revision"}}
        try:
            response = call_tool(tool, dict(arguments))
        except Exception as error:
            detail = _taskinity_error_detail(error)
            status = detail["status"]
            if status == 429:
                return {"status": "again", "result": detail}
            if status in _TASKINITY_REFUSED_STATUSES:
                return {"status": "failed", "result": detail}
            return {"status": "unclear", "result": detail}
        if isinstance(response, dict) and response.get("ok") is True:
            return {"status": "done", "result": response}
        return {"status": "unclear", "result": None}
    return harness
