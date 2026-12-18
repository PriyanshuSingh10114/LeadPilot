# Prompt inventory

qualification_v1 is the terse baseline. qualification_v2 adds quoted evidence examples, multilingual context, negative cases and explicit uncertainty. Both append conversation_v1 for reply context. repair_v1 is appended once on failed validation. clarification_v1 documents template intent. The actual questions live in backend/policy.py and require no inference.

Generate schema.json with `python -m backend.policy`. The runtime passes Facts.model_json_schema() in strict mode. The trace hashes the initial qualification and conversation text together with SHA-256. Repairs have a counter. The returned model identifier replaces the configured name on success. Fixture mode records the configured variant metadata and uses no prompt.
