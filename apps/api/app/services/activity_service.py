import uuid
from collections import Counter

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.core.enums import (
    ActivityDomain,
    ActivityStatus,
    AgentReviewStatus,
    Difficulty,
    EntryPublishStatus,
    MarketDemandBand,
    UserRole,
)
from app.models.activity import Activity
from app.models.activity_entry import (
    ActivityEntry,
    EntryComment,
    EntryEndorsement,
)
from app.models.user import User
from app.schemas.activity import (
    ActivityComparisonRow,
    ActivityCompareResponse,
    ActivityCreate,
    ActivityDetail,
    ActivityEntryCreate,
    ActivityEntryResponse,
    ActivityEntryUpdate,
    ActivityResponse,
    ActivityUpdate,
    EndorsementToggleResponse,
    EntryCommentCreate,
    EntryCommentResponse,
    SourceCitation,
    _ActivityRef,
)
from app.services.profile_service import user_summary


def _initial_entry_state() -> tuple[str, str]:
    """Return (agent_review_status, publish_status) for a new submission."""
    if settings.ENABLE_AGENT_REVIEW:
        return (
            AgentReviewStatus.PENDING.value,
            EntryPublishStatus.AUTHOR_DRAFT.value,
        )
    return (
        AgentReviewStatus.BYPASSED.value,
        EntryPublishStatus.PUBLISHED.value,
    )


def _entry_count(db: Session, activity_id: uuid.UUID) -> int:
    return db.execute(
        select(func.count(ActivityEntry.id))
        .where(ActivityEntry.activity_id == activity_id)
        .where(ActivityEntry.publish_status == EntryPublishStatus.PUBLISHED.value)
    ).scalar_one()


def _activity_detail(db: Session, activity: Activity) -> ActivityDetail:
    base = ActivityResponse.model_validate(activity).model_dump()
    return ActivityDetail(**base, entry_count=_entry_count(db, activity.id))


# --- Activity (taxonomy) --------------------------------------------------------


def list_activities(
    db: Session,
    domain: ActivityDomain | None,
    status_filter: ActivityStatus | None,
    page: int,
    page_size: int,
) -> tuple[list[ActivityDetail], int]:
    base = select(Activity)
    if domain:
        base = base.where(Activity.domain == domain.value)
    if status_filter:
        base = base.where(Activity.status == status_filter.value)
    total = db.execute(
        select(func.count()).select_from(base.subquery())
    ).scalar_one()
    rows = db.execute(
        base.order_by(Activity.name_en)
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).scalars().all()
    return [_activity_detail(db, a) for a in rows], total


def get_activity(db: Session, activity_id: uuid.UUID) -> ActivityDetail:
    activity = db.get(Activity, activity_id)
    if activity is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Activity not found"
        )
    return _activity_detail(db, activity)


def create_activity(db: Session, payload: ActivityCreate) -> ActivityDetail:
    existing = db.execute(
        select(Activity).where(Activity.name_en == payload.name_en)
    ).scalar_one_or_none()
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Activity '{payload.name_en}' already exists",
        )
    activity = Activity(
        domain=payload.domain.value,
        name_en=payload.name_en,
        name_ta=payload.name_ta,
        description=payload.description,
        status=payload.status.value,
    )
    db.add(activity)
    db.commit()
    db.refresh(activity)
    return _activity_detail(db, activity)


def update_activity(
    db: Session, activity_id: uuid.UUID, payload: ActivityUpdate
) -> ActivityDetail:
    activity = db.get(Activity, activity_id)
    if activity is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Activity not found"
        )
    data = payload.model_dump(exclude_unset=True)
    for field, value in data.items():
        if value is None:
            continue
        if field in ("domain", "status") and value is not None:
            setattr(activity, field, value.value if hasattr(value, "value") else value)
        else:
            setattr(activity, field, value)
    db.commit()
    db.refresh(activity)
    return _activity_detail(db, activity)


# --- Entries --------------------------------------------------------------------


def _entry_response(
    db: Session, entry: ActivityEntry, current_user: User | None
) -> ActivityEntryResponse:
    endorsement_count = db.execute(
        select(func.count(EntryEndorsement.id)).where(
            EntryEndorsement.entry_id == entry.id
        )
    ).scalar_one()
    comment_count = db.execute(
        select(func.count(EntryComment.id)).where(EntryComment.entry_id == entry.id)
    ).scalar_one()
    my_endorsement = False
    if current_user is not None:
        my_endorsement = db.execute(
            select(EntryEndorsement.id)
            .where(EntryEndorsement.entry_id == entry.id)
            .where(EntryEndorsement.user_id == current_user.id)
        ).scalar_one_or_none() is not None
    sources = [SourceCitation.model_validate(s) for s in (entry.sources or [])]
    return ActivityEntryResponse(
        id=entry.id,
        activity=_ActivityRef.model_validate(entry.activity),
        author=user_summary(db, entry.author),
        district=entry.district,
        title=entry.title,
        summary=entry.summary,
        content=entry.content,
        capital_inr_min=entry.capital_inr_min,
        capital_inr_max=entry.capital_inr_max,
        time_to_revenue_months_min=entry.time_to_revenue_months_min,
        time_to_revenue_months_max=entry.time_to_revenue_months_max,
        land_required_acres_min=entry.land_required_acres_min,
        land_required_acres_max=entry.land_required_acres_max,
        difficulty=Difficulty(entry.difficulty) if entry.difficulty else None,
        market_demand_local=MarketDemandBand(entry.market_demand_local)
        if entry.market_demand_local
        else None,
        market_demand_state=MarketDemandBand(entry.market_demand_state)
        if entry.market_demand_state
        else None,
        market_demand_country=MarketDemandBand(entry.market_demand_country)
        if entry.market_demand_country
        else None,
        market_demand_international=MarketDemandBand(entry.market_demand_international)
        if entry.market_demand_international
        else None,
        sources=sources,
        agent_review_status=AgentReviewStatus(entry.agent_review_status),
        publish_status=EntryPublishStatus(entry.publish_status),
        endorsement_count=endorsement_count,
        comment_count=comment_count,
        my_endorsement=my_endorsement,
        created_at=entry.created_at,
        updated_at=entry.updated_at,
    )


def _serialize_sources(sources: list[SourceCitation]) -> list[dict]:
    # Pydantic mode='json' converts HttpUrl -> str and date -> ISO.
    return [s.model_dump(mode="json") for s in sources]


def list_entries(
    db: Session,
    *,
    activity_id: uuid.UUID | None,
    district: str | None,
    author_id: uuid.UUID | None,
    page: int,
    page_size: int,
    current_user: User | None,
) -> tuple[list[ActivityEntryResponse], int]:
    base = (
        select(ActivityEntry)
        .options(
            selectinload(ActivityEntry.activity),
            selectinload(ActivityEntry.author),
        )
        .where(ActivityEntry.publish_status == EntryPublishStatus.PUBLISHED.value)
    )
    if activity_id:
        base = base.where(ActivityEntry.activity_id == activity_id)
    if district:
        base = base.where(ActivityEntry.district == district)
    if author_id:
        base = base.where(ActivityEntry.author_id == author_id)
    total = db.execute(
        select(func.count()).select_from(base.subquery())
    ).scalar_one()
    rows = db.execute(
        base.order_by(ActivityEntry.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).scalars().all()
    return [_entry_response(db, e, current_user) for e in rows], total


def get_entry(
    db: Session, entry_id: uuid.UUID, current_user: User | None
) -> ActivityEntryResponse:
    entry = db.get(ActivityEntry, entry_id)
    if entry is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Entry not found"
        )
    if (
        entry.publish_status != EntryPublishStatus.PUBLISHED.value
        and (current_user is None or current_user.id != entry.author_id)
        and (current_user is None or current_user.role != UserRole.ADMIN.value)
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Entry not found"
        )
    return _entry_response(db, entry, current_user)


def create_entry(
    db: Session,
    user: User,
    activity_id: uuid.UUID,
    payload: ActivityEntryCreate,
) -> ActivityEntryResponse:
    activity = db.get(Activity, activity_id)
    if activity is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Activity not found"
        )
    if activity.status != ActivityStatus.PUBLISHED.value:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot add entries to an archived activity",
        )
    agent_status, publish_status = _initial_entry_state()
    entry = ActivityEntry(
        activity_id=activity_id,
        author_id=user.id,
        district=payload.district,
        title=payload.title,
        summary=payload.summary,
        content=payload.content,
        capital_inr_min=payload.capital_inr_min,
        capital_inr_max=payload.capital_inr_max,
        time_to_revenue_months_min=payload.time_to_revenue_months_min,
        time_to_revenue_months_max=payload.time_to_revenue_months_max,
        land_required_acres_min=payload.land_required_acres_min,
        land_required_acres_max=payload.land_required_acres_max,
        difficulty=payload.difficulty.value if payload.difficulty else None,
        market_demand_local=payload.market_demand_local.value
        if payload.market_demand_local
        else None,
        market_demand_state=payload.market_demand_state.value
        if payload.market_demand_state
        else None,
        market_demand_country=payload.market_demand_country.value
        if payload.market_demand_country
        else None,
        market_demand_international=payload.market_demand_international.value
        if payload.market_demand_international
        else None,
        sources=_serialize_sources(payload.sources),
        agent_review_status=agent_status,
        publish_status=publish_status,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return _entry_response(db, entry, user)


def update_entry(
    db: Session,
    user: User,
    entry_id: uuid.UUID,
    payload: ActivityEntryUpdate,
) -> ActivityEntryResponse:
    entry = db.get(ActivityEntry, entry_id)
    if entry is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Entry not found"
        )
    if entry.author_id != user.id and user.role != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the author can edit this entry",
        )
    data = payload.model_dump(exclude_unset=True)
    if "sources" in data:
        # Re-validate via Pydantic to coerce types and check shape
        data["sources"] = _serialize_sources(
            [SourceCitation.model_validate(s) for s in data["sources"] or []]
        )
    for field, value in data.items():
        if hasattr(value, "value"):
            value = value.value
        setattr(entry, field, value)
    db.commit()
    db.refresh(entry)
    return _entry_response(db, entry, user)


def delete_entry(db: Session, user: User, entry_id: uuid.UUID) -> None:
    entry = db.get(ActivityEntry, entry_id)
    if entry is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Entry not found"
        )
    if entry.author_id != user.id and user.role != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the author can delete this entry",
        )
    db.delete(entry)
    db.commit()


# --- Endorsement ---------------------------------------------------------------


def toggle_endorsement(
    db: Session, user: User, entry_id: uuid.UUID
) -> EndorsementToggleResponse:
    entry = db.get(ActivityEntry, entry_id)
    if entry is None or entry.publish_status != EntryPublishStatus.PUBLISHED.value:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Entry not found"
        )
    existing = db.execute(
        select(EntryEndorsement)
        .where(EntryEndorsement.entry_id == entry_id)
        .where(EntryEndorsement.user_id == user.id)
    ).scalar_one_or_none()
    if existing is not None:
        db.delete(existing)
        endorsed = False
    else:
        db.add(EntryEndorsement(entry_id=entry_id, user_id=user.id))
        endorsed = True
    db.commit()
    count = db.execute(
        select(func.count(EntryEndorsement.id)).where(
            EntryEndorsement.entry_id == entry_id
        )
    ).scalar_one()
    return EndorsementToggleResponse(
        entry_id=entry_id, endorsed=endorsed, endorsement_count=count
    )


# --- Comments ------------------------------------------------------------------


def list_comments(
    db: Session, entry_id: uuid.UUID
) -> list[EntryCommentResponse]:
    if db.get(ActivityEntry, entry_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Entry not found"
        )
    rows = db.execute(
        select(EntryComment)
        .where(EntryComment.entry_id == entry_id)
        .order_by(EntryComment.created_at.asc())
    ).scalars().all()
    return [
        EntryCommentResponse(
            id=c.id,
            entry_id=c.entry_id,
            content=c.content,
            author=user_summary(db, c.author),
            created_at=c.created_at,
        )
        for c in rows
    ]


def create_comment(
    db: Session,
    user: User,
    entry_id: uuid.UUID,
    payload: EntryCommentCreate,
) -> EntryCommentResponse:
    if db.get(ActivityEntry, entry_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Entry not found"
        )
    comment = EntryComment(
        entry_id=entry_id, author_id=user.id, content=payload.content
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return EntryCommentResponse(
        id=comment.id,
        entry_id=comment.entry_id,
        content=comment.content,
        author=user_summary(db, user),
        created_at=comment.created_at,
    )


# --- Compare aggregator -------------------------------------------------------


def _mode_or_none(values: list[str | None]) -> str | None:
    filtered = [v for v in values if v is not None]
    if not filtered:
        return None
    counter = Counter(filtered)
    return counter.most_common(1)[0][0]


def compare_activities(
    db: Session, activity_ids: list[uuid.UUID]
) -> ActivityCompareResponse:
    if not activity_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide at least one activity id",
        )
    if len(activity_ids) > 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At most 8 activities can be compared at once",
        )
    activities = db.execute(
        select(Activity).where(Activity.id.in_(activity_ids))
    ).scalars().all()
    found_ids = {a.id for a in activities}
    missing = [str(i) for i in activity_ids if i not in found_ids]
    if missing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Activity not found: {missing[0]}",
        )

    rows: list[ActivityComparisonRow] = []
    # Preserve user-supplied ordering
    by_id = {a.id: a for a in activities}
    for aid in activity_ids:
        activity = by_id[aid]
        # Aggregate over published entries
        published_entries = db.execute(
            select(ActivityEntry)
            .where(ActivityEntry.activity_id == aid)
            .where(ActivityEntry.publish_status == EntryPublishStatus.PUBLISHED.value)
        ).scalars().all()
        if not published_entries:
            rows.append(
                ActivityComparisonRow(
                    activity=ActivityResponse.model_validate(activity),
                    entry_count=0,
                    capital_inr_min=None,
                    capital_inr_max=None,
                    time_to_revenue_months_min=None,
                    time_to_revenue_months_max=None,
                    land_required_acres_min=None,
                    land_required_acres_max=None,
                    dominant_difficulty=None,
                    dominant_market_demand_state=None,
                )
            )
            continue
        cap_mins = [e.capital_inr_min for e in published_entries if e.capital_inr_min is not None]
        cap_maxs = [e.capital_inr_max for e in published_entries if e.capital_inr_max is not None]
        time_mins = [e.time_to_revenue_months_min for e in published_entries if e.time_to_revenue_months_min is not None]
        time_maxs = [e.time_to_revenue_months_max for e in published_entries if e.time_to_revenue_months_max is not None]
        land_mins = [e.land_required_acres_min for e in published_entries if e.land_required_acres_min is not None]
        land_maxs = [e.land_required_acres_max for e in published_entries if e.land_required_acres_max is not None]
        diff_mode = _mode_or_none([e.difficulty for e in published_entries])
        demand_mode = _mode_or_none([e.market_demand_state for e in published_entries])

        rows.append(
            ActivityComparisonRow(
                activity=ActivityResponse.model_validate(activity),
                entry_count=len(published_entries),
                capital_inr_min=min(cap_mins) if cap_mins else None,
                capital_inr_max=max(cap_maxs) if cap_maxs else None,
                time_to_revenue_months_min=min(time_mins) if time_mins else None,
                time_to_revenue_months_max=max(time_maxs) if time_maxs else None,
                land_required_acres_min=min(land_mins) if land_mins else None,
                land_required_acres_max=max(land_maxs) if land_maxs else None,
                dominant_difficulty=Difficulty(diff_mode) if diff_mode else None,
                dominant_market_demand_state=MarketDemandBand(demand_mode)
                if demand_mode
                else None,
            )
        )
    return ActivityCompareResponse(rows=rows)
