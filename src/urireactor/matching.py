"""Which executor can do this? One matrix of needs against confirmed facts (docs/MATCHING.md)."""

import hashlib

from .reactor import _SCOPE, _URI, GAP, RECORD, ReactorError, micros

MATCH = "uritime.urireactor/match/v1alpha1"
_NEED = {"goal", "type", "scope", "mode", "capabilities", "max_cost", "max_seconds"}
_EXECUTOR = {"id", "version", "uri", "facts"}
_FACT = {"about", "of", "value", "version", "by", "evidence", "until"}
_MODES = ("read", "execute")
_FLOATING = {"latest", "any", "*"}


def _uri(value):
    return isinstance(value, str) and _URI.fullmatch(value) is not None


def _text(value):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= 2000


def _count(value):
    return type(value) is int and value >= 0


def _modes(value):
    return isinstance(value, list) and all(mode in _MODES for mode in value)


_VALUES = {"capability": lambda value: type(value) is bool, "regression": lambda value: type(value) is bool,
           "permission": _modes, "cost": _count, "seconds": _count}


def _wrong(message):
    return ReactorError("REACTOR-MATCH", message)


def _check_need(need):
    if not isinstance(need, dict) or set(need) != _NEED:
        raise _wrong("wrong fields of the need")
    names = need["capabilities"]
    if not isinstance(names, list) or not names or not all(map(_uri, names)) or len(set(names)) != len(names):
        raise _wrong("capabilities must be different URIs, at least one")
    if not _uri(need["goal"]) or not _text(need["type"]) or need["mode"] not in _MODES:
        raise _wrong("wrong goal, type or mode")
    if not isinstance(need["scope"], str) or not _SCOPE.fullmatch(need["scope"]):
        raise _wrong("wrong scope")
    if not _count(need["max_cost"]) or not _count(need["max_seconds"]):
        raise _wrong("max_cost and max_seconds must be whole numbers, not negative")


def _check_executors(executors):
    for executor in executors:
        if not isinstance(executor, dict) or set(executor) != _EXECUTOR or not isinstance(executor["facts"], list):
            raise _wrong("wrong fields of an executor")
        if not _uri(executor["id"]) or not _uri(executor["uri"]):
            raise _wrong("the id and uri of an executor must be URIs")
        if not _text(executor["version"]) or executor["version"].strip().lower() in _FLOATING:
            raise _wrong(f"{executor['id']} needs an exact version")
        for fact in executor["facts"]:
            if not isinstance(fact, dict) or set(fact) != _FACT or fact["about"] not in _VALUES:
                raise _wrong(f"wrong fact of {executor['id']}")
            if (not _VALUES[fact["about"]](fact["value"]) or not _uri(fact["by"]) or not _uri(fact["evidence"])
                    or not _text(fact["of"]) or not _text(fact["version"])):
                raise _wrong(f"wrong {fact['about']} fact of {executor['id']}")
            micros(fact["until"])
    if len({executor["id"] for executor in executors}) != len(executors):
        raise _wrong("the same executor is listed twice")


def _cell(answer, reason, facts=(), value=None):
    evidence = sorted({fact["evidence"] for fact in facts})
    return {"answer": answer, "reason": reason, "value": value, "evidence": evidence}


def _look(executor, about, of, now, fits):
    """One cell: ``yes`` or ``no`` from confirmed facts, otherwise ``unknown`` with the reason."""
    facts = [fact for fact in executor["facts"] if (fact["about"], fact["of"]) == (about, of)]
    for keep, reason in ((lambda fact: True, "nobody has checked this"),
                         (lambda fact: fact["by"] != executor["id"], "only the executor itself says so"),
                         (lambda fact: fact["version"] == executor["version"], "checked for another version"),
                         (lambda fact: micros(fact["until"]) > now, "the check is too old")):
        facts = [fact for fact in facts if keep(fact)]
        if not facts:
            return _cell("unknown", reason)
    value = facts[0]["value"]
    if any(fact["value"] != value for fact in facts):
        return _cell("unknown", "the checks contradict each other", facts)
    return _cell("yes" if fits(value) else "no", "checked", facts, value)


def _row(need, executor, lessons, now):
    row = {f"capability {name}": _look(executor, "capability", name, now, lambda value: value)
           for name in need["capabilities"]}
    row["permission"] = _look(executor, "permission", need["scope"], now, lambda value: need["mode"] in value)
    row["cost"] = _look(executor, "cost", need["type"], now, lambda value: value <= need["max_cost"])
    row["seconds"] = _look(executor, "seconds", need["type"], now, lambda value: value <= need["max_seconds"])
    for lesson in lessons:
        if _about(lesson) == (executor["id"], need["type"], need["scope"]):
            row[f"regression {lesson['id']}"] = _look(executor, "regression", lesson["id"], now, lambda value: value)
    return row


def _about(lesson):
    try:
        if lesson["schema"] != GAP or lesson["property"] != "executor.fit" or not _uri(lesson["id"]):
            raise KeyError
        return (lesson["conditions"]["executor"]["value"], lesson["conditions"]["type"]["value"], lesson["scope"])
    except (KeyError, TypeError):
        raise _wrong("this is not a lesson") from None


def match(need, executors, now, lessons=(), prefer=()):
    """Compare a need with every executor and return the whole matrix.

    ``status`` is ``fit`` (exactly one choice), ``ambiguous``, ``unknown`` (a check is missing) or ``no_fit``.
    ``prefer`` orders several fitting executors by ``cost`` and ``seconds``; without it nobody is chosen
    among them. ``now`` is in microseconds since the epoch.
    """
    executors, lessons, prefer = list(executors), list(lessons), tuple(prefer)
    _check_need(need)
    _check_executors(executors)
    if not set(prefer) <= {"cost", "seconds"}:
        raise _wrong("prefer knows only cost and seconds")
    matrix = {executor["id"]: _row(need, executor, lessons, now) for executor in executors}
    variants, missing = [], []
    for executor in executors:
        row = matrix[executor["id"]]
        answers = {cell["answer"] for cell in row.values()}
        if answers == {"yes"}:
            variants.append({"executor": executor["id"], "version": executor["version"], "uri": executor["uri"],
                             "cost": row["cost"]["value"], "seconds": row["seconds"]["value"]})
        elif "no" not in answers:  # checking more can still help here
            missing += [{"executor": executor["id"], "need": name, "reason": cell["reason"]}
                        for name, cell in row.items() if cell["answer"] == "unknown"]

    def rank(variant):
        return [variant[name] for name in prefer]
    variants.sort(key=lambda variant: (rank(variant), variant["executor"]))
    chosen = None
    if variants and (len(variants) == 1 or rank(variants[0]) != rank(variants[1])):
        chosen = variants[0]
    status = "fit" if chosen else "ambiguous" if variants else "unknown" if missing else "no_fit"
    return {"schema": MATCH, "need": need, "status": status, "chosen": chosen, "variants": variants,
            "missing": missing, "matrix": matrix}


def lesson(receipt, need, executor):
    """Turn a ``failed`` or ``unknown`` receipt of the reactor into a URG gap with a hypothesis.

    While this gap is in ``lessons``, the executor does not fit the same type and scope until somebody else
    confirms a regression run. The same receipt always gives the same gap.
    """
    _check_need(need)
    _check_executors([executor])
    try:
        data = receipt["data"]
        right = (receipt["schema"], receipt["type"]) == (RECORD, "reaction.receipt")
        state, target = data["state"], (data["plan"] or {}).get("uri")
        micros(receipt["at"])
        source = receipt["id"]
        event = receipt["event"]
    except (KeyError, TypeError, AttributeError):
        raise _wrong("this is not a receipt") from None
    if not right or state not in ("failed", "unknown") or target != executor["uri"]:
        raise _wrong("a lesson needs a failed or unknown receipt of this executor")
    seed = hashlib.sha256(f"{source}|{executor['id']}".encode()).hexdigest()
    return {"schema": GAP, "id": f"urn:uritime:gap:lesson-{seed[:40]}", "revision": 1, "previous": None,
            "scope": need["scope"], "target": executor["id"], "property": "executor.fit", "unit": "1",
            "frame": event, "phenomenon": receipt["at"], "region": None,
            "conditions": {"executor": {"type": "text", "value": executor["id"]},
                           "version": {"type": "text", "value": executor["version"]},
                           "type": {"type": "text", "value": need["type"]}},
            "recognized_at": receipt["at"], "recorded_at": receipt["at"],
            "hypothesis": {"value": {"type": "boolean", "value": False},
                           "basis": f"The reaction ended as {state}: {source}. The cause is not known."},
            "expected_evidence": "A regression run of this executor for this type and scope, checked by somebody else."}


def matching_route(need, payload, executors, clock, lessons=lambda: (), prefer=(), report=lambda event, result: None):
    """Build a ``route`` for ``Reactor.step`` that starts only the one executor that fits.

    ``need(event)`` returns the need, ``payload(event, variant)`` the payload for the chosen executor.
    ``executors()`` and ``lessons()`` are read again for each event. ``report(event, result)`` gets the matrix
    before anything starts, also when nobody fits. Without a choice the event becomes a gap ``reaction.route``.
    """
    def route(event):
        wanted = need(event)
        result = match(wanted, executors(), clock(), lessons(), prefer)
        report(event, result)
        chosen = result["chosen"]
        if chosen is None:
            return None
        return {"uri": chosen["uri"], "mode": wanted["mode"], "payload": payload(event, chosen), "cost": chosen["cost"]}
    return route
