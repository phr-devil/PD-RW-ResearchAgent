"""Declaration-only audit. Never authenticates author, evidence, or permissions."""
from typing import Any

KINDS = {"theory", "simulation", "empirical", "engineering"}
STATES = {"not_run", "invalid", "inconclusive", "positive", "negative"}
CLAIM_STATES = {"candidate", "limited", "confirmed", "refuted"}


def audit(packet: Any) -> dict:
    issues: list[str] = []

    def need_text(value: Any, name: str) -> bool:
        valid = isinstance(value, str) and bool(value.strip())
        if not valid:
            issues.append(f"{name}: nonempty text required")
        return valid

    def enum(value: Any, choices: set[str], name: str) -> bool:
        valid = isinstance(value, str) and value in choices
        if not valid:
            issues.append(f"{name}: invalid value")
        return valid

    def records(value: Any, name: str) -> dict:
        out = {}
        if not isinstance(value, list):
            issues.append(f"{name}: list required")
            return out
        for i, item in enumerate(value):
            if not isinstance(item, dict):
                issues.append(f"{name}[{i}]: object required")
                continue
            ident = item.get("id")
            if not need_text(ident, f"{name}[{i}].id"):
                continue
            if ident in out:
                issues.append(f"{name}: duplicate ID {ident}")
                continue
            out[ident] = item
        return out

    if not isinstance(packet, dict):
        issues.append("packet: object required")
        packet = {}
    for field in ("project_ref", "rule_ref", "question", "next_action", "decision_reason"):
        need_text(packet.get(field), field)
    evidence = records(packet.get("evidence"), "evidence")
    claims = records(packet.get("claims"), "claims")
    for ident, item in evidence.items():
        name = f"evidence.{ident}"
        enum(item.get("kind"), KINDS, name + ".kind")
        if enum(item.get("state"), STATES, name + ".state") and item["state"] != "not_run":
            need_text(item.get("source_ref"), name + ".source_ref")
        if "independent" in item and type(item["independent"]) is not bool:
            issues.append(name + ".independent: boolean required")
    for ident, claim in claims.items():
        name = f"claims.{ident}"
        kind, state = claim.get("kind"), claim.get("state")
        enum(kind, KINDS, name + ".kind")
        enum(state, CLAIM_STATES, name + ".state")
        for field in ("statement", "scope"):
            need_text(claim.get(field), name + "." + field)
        refs = claim.get("evidence_ids")
        if not isinstance(refs, list) or any(not isinstance(x, str) for x in refs):
            issues.append(name + ".evidence_ids: list of IDs required")
            refs = []
        if len(set(refs)) != len(refs):
            issues.append(name + ".evidence_ids: duplicate IDs")
        linked = []
        for ref in refs:
            if ref not in evidence:
                issues.append(name + f": missing evidence {ref}")
            else:
                linked.append(evidence[ref])
        if state == "confirmed":
            # A strict minimum declaration check, never a scientific confirmation.
            if not any(e.get("kind") == kind and e.get("state") == "positive"
                       and e.get("independent") is True for e in linked):
                issues.append(name + ": confirmed requires declared positive independent evidence of matching kind")
            if any(e.get("state") in ("invalid", "negative") for e in linked):
                need_text(claim.get("conflict_resolution_ref"), name + ".conflict_resolution_ref")
            need_text(claim.get("confirmation_protocol_ref"), name + ".confirmation_protocol_ref")
    return {
        "status": "DECLARATION_ISSUES" if issues else "DECLARATIONS_ONLY_OK",
        "issues": issues,
        "scientific_validity_verified": False,
        "authorization_verified": False,
        "execution_authorized": False,
    }
