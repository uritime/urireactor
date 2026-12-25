"""Harnesses for URI Bus, Planfile and the capability binding of tellmesh/uricontrol (docs/SPEC.md)."""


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
