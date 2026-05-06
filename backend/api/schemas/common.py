from __future__ import annotations

from pydantic import BaseModel, Field


class Problem(BaseModel):
    """RFC 7807 problem details."""

    type: str = Field(default="about:blank")
    title: str
    status: int
    detail: str | None = None
    instance: str | None = None
    code: str | None = None
