"""Base models for Asana API."""

from pydantic import BaseModel, ConfigDict


class AsanaModel(BaseModel):
    """Base model for all Asana resources."""

    model_config = ConfigDict(extra="ignore")

    gid: str
