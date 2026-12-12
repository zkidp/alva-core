"""Shared model-facing plain text and UTF-8 pagination for T0/T1/N."""
from dataclasses import dataclass

REPLY_BYTES = 12_000


@dataclass(frozen=True)
class Page:
    text: str
    next_offset: int | None
    code: str
    source_code: str | None = None


def source_fragment(text, ranges, offset, size):
    """Source-only intersections with a rendered UTF-8 page; omit locations."""
    data = text.encode()
    end = offset + size
    fragments = [data[max(start, offset):min(stop, end)].decode()
                 for start, stop in ranges if max(start, offset) < min(stop, end)]
    return "\n".join(fragments)


def code_page(identifier: str, code: str, offset: int = 0) -> Page:
    """An offset is a UTF-8 byte offset in the named result."""
    if not identifier or len(identifier.encode()) > 512 or any(c in identifier for c in "\r\n\x00"):
        raise ValueError("Invalid result identifier")
    if type(offset) is not int or offset < 0:
        raise ValueError("Invalid continuation offset")
    data = code.encode()
    if offset > len(data) or (offset < len(data) and data[offset] & 0xC0 == 0x80):
        raise ValueError("Offset must be on a UTF-8 boundary")
    header = f"code {identifier} offset={offset}"
    end = min(len(data), offset + REPLY_BYTES - len(header.encode()) - 32)
    while end < len(data) and data[end] & 0xC0 == 0x80:
        end -= 1
    next_offset = end if end < len(data) else None
    chunk = data[offset:end].decode()
    continuation = f" next={next_offset}" if next_offset is not None else ""
    text = f"{header}{continuation}\n{chunk}"
    assert len(text.encode()) <= REPLY_BYTES
    return Page(text, next_offset, chunk)


def provider_message(tool_call_id: str, page: Page) -> dict:
    return {"role": "tool", "tool_call_id": tool_call_id, "content": page.text}
