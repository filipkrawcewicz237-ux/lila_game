from __future__ import annotations

_MARKERS = ("ВОПРОС:", "QUESTION:")


def split_interpretation(text: str) -> tuple[str, str | None]:
    """Делит ответ модели на разбор и финальный вопрос. Текст намерения не логируем."""
    raw = (text or "").strip()
    if not raw:
        return "", None
    lines = raw.splitlines()
    for index in range(len(lines) - 1, -1, -1):
        line = lines[index].strip()
        if not line:
            continue
        for marker in _MARKERS:
            if line.upper().startswith(marker.upper()) or line.startswith(marker):
                question = line.split(":", 1)[-1].strip().strip(" «»\"'")
                body = "\n".join(lines[:index]).strip()
                return body, question or None
    return _split_trailing_question(raw)


def _split_trailing_question(raw: str) -> tuple[str, str | None]:
    chunks = [part.strip() for part in raw.split("\n\n") if part.strip()]
    if not chunks:
        return raw, None
    last = chunks[-1]
    if last.endswith("?") and len(last) <= 280 and not last.startswith("Тебе выпала"):
        body = "\n\n".join(chunks[:-1]).strip()
        return body or raw, last
    return raw, None
