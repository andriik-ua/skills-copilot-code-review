"""Public announcements and authenticated management endpoints."""

from datetime import date, datetime, timezone
from typing import Optional
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator, model_validator

from ..database import announcements_collection
from .auth import current_teacher

router = APIRouter(prefix="/announcements", tags=["announcements"])


class AnnouncementInput(BaseModel):
    message: str = Field(min_length=1, max_length=500)
    start_date: Optional[date] = None
    expiration_date: date

    @field_validator("message")
    @classmethod
    def message_is_not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Message cannot be blank")
        return value

    @model_validator(mode="after")
    def dates_are_ordered(self):
        if self.start_date and self.start_date > self.expiration_date:
            raise ValueError("Start date must not be after expiration date")
        return self


def serialize_announcement(announcement):
    return {
        "id": announcement["_id"],
        "message": announcement["message"],
        "start_date": announcement.get("start_date"),
        "expiration_date": announcement["expiration_date"]
    }


def announcement_document(data: AnnouncementInput):
    return {
        "message": data.message,
        "start_date": data.start_date.isoformat() if data.start_date else None,
        "expiration_date": data.expiration_date.isoformat()
    }


@router.get("")
def active_announcements():
    """Return announcements active today, using UTC calendar dates."""
    today = datetime.now(timezone.utc).date().isoformat()
    query = {
        "expiration_date": {"$gte": today},
        "$or": [{"start_date": None}, {"start_date": {"$lte": today}}]
    }
    return [serialize_announcement(item) for item in announcements_collection.find(query).sort("_id", 1)]


@router.get("/manage", dependencies=[Depends(current_teacher)])
def list_announcements():
    """Return all announcements, including scheduled and expired entries."""
    return [serialize_announcement(item) for item in announcements_collection.find().sort("_id", 1)]


@router.post("", status_code=201, dependencies=[Depends(current_teacher)])
def create_announcement(data: AnnouncementInput):
    """Create an announcement."""
    document = {"_id": uuid4().hex, **announcement_document(data)}
    announcements_collection.insert_one(document)
    return serialize_announcement(document)


@router.put("/{announcement_id}", dependencies=[Depends(current_teacher)])
def update_announcement(announcement_id: str, data: AnnouncementInput):
    """Update an announcement."""
    document = announcement_document(data)
    result = announcements_collection.update_one({"_id": announcement_id}, {"$set": document})
    if not result.matched_count:
        raise HTTPException(status_code=404, detail="Announcement not found")
    return serialize_announcement({"_id": announcement_id, **document})


@router.delete("/{announcement_id}", dependencies=[Depends(current_teacher)])
def delete_announcement(announcement_id: str):
    """Delete an announcement."""
    result = announcements_collection.delete_one({"_id": announcement_id})
    if not result.deleted_count:
        raise HTTPException(status_code=404, detail="Announcement not found")
    return {"message": "Announcement deleted"}
