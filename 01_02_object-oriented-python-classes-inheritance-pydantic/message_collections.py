"""Use Python collections to prepare conversation history and topic tags."""


def latest_messages(messages: list[dict], limit: int = 3) -> list[dict]:
    """Return up to limit recent messages in their original order."""
    if limit < 1:
        raise ValueError("limit must be positive")
    return messages[-limit:]


def topic_tags_in_order(topic_tags: list[str]) -> list[str]:
    """Remove duplicate tags while retaining first-seen order."""
    seen = set()
    unique = []
    for tag in topic_tags:
        if tag not in seen:
            seen.add(tag)
            unique.append(tag)
    return unique


def make_history(messages: list[dict], limit: int = 3) -> list[tuple[str, str]]:
    """Represent recent role/content pairs as tuples for display."""
    return [(message["role"], message["content"])
            for message in latest_messages(messages, limit)]


def count_by_role(messages: list[dict]) -> dict[str, int]:
    """Count messages for each role using dictionary lookup."""
    counts = {}
    for message in messages:
        role = message["role"]
        counts[role] = counts.get(role, 0) + 1
    return counts
