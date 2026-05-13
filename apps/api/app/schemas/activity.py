import uuid
from datetime import date, datetime
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator

from app.core.enums import (
    ActivityDomain,
    ActivityStatus,
    AgentReviewStatus,
    Difficulty,
    EntryPublishStatus,
    MarketDemandBand,
)
from app.schemas.user import UserSummary


class SourceCitation(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    url: HttpUrl
    accessed_at: date
    notes: str | None = Field(default=None, max_length=500)


class ActivityCreate(BaseModel):
    domain: ActivityDomain = ActivityDomain.AGRICULTURE
    name_en: str = Field(min_length=1, max_length=200)
    name_ta: str | None = Field(default=None, max_length=200)
    description: str | None = Field(default=None, max_length=4000)
    status: ActivityStatus = ActivityStatus.PUBLISHED


class ActivityUpdate(BaseModel):
    domain: ActivityDomain | None = None
    name_en: str | None = Field(default=None, min_length=1, max_length=200)
    name_ta: str | None = Field(default=None, max_length=200)
    description: str | None = Field(default=None, max_length=4000)
    status: ActivityStatus | None = None


class ActivityResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    domain: ActivityDomain
    name_en: str
    name_ta: str | None
    description: str | None
    status: ActivityStatus
    created_at: datetime
    updated_at: datetime


class ActivityDetail(ActivityResponse):
    entry_count: int


# --- Activity entries -----------------------------------------------------------

_QUANTITATIVE_FIELDS = (
    "capital_inr_min",
    "capital_inr_max",
    "time_to_revenue_months_min",
    "time_to_revenue_months_max",
    "land_required_acres_min",
    "land_required_acres_max",
    "market_demand_local",
    "market_demand_state",
    "market_demand_country",
    "market_demand_international",
)


class ActivityEntryBase(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    summary: str | None = Field(default=None, max_length=1000)
    content: str = Field(min_length=1, max_length=40000)
    district: str | None = Field(default=None, max_length=100)
    capital_inr_min: int | None = Field(default=None, ge=0)
    capital_inr_max: int | None = Field(default=None, ge=0)
    time_to_revenue_months_min: int | None = Field(default=None, ge=0, le=600)
    time_to_revenue_months_max: int | None = Field(default=None, ge=0, le=600)
    land_required_acres_min: float | None = Field(default=None, ge=0)
    land_required_acres_max: float | None = Field(default=None, ge=0)
    difficulty: Difficulty | None = None
    market_demand_local: MarketDemandBand | None = None
    market_demand_state: MarketDemandBand | None = None
    market_demand_country: MarketDemandBand | None = None
    market_demand_international: MarketDemandBand | None = None
    sources: list[SourceCitation] = Field(default_factory=list)

    @model_validator(mode="after")
    def _enforce_citations_and_ranges(self) -> Self:
        # Range sanity: max >= min where both set
        for prefix in (
            "capital_inr",
            "time_to_revenue_months",
            "land_required_acres",
        ):
            lo = getattr(self, f"{prefix}_min")
            hi = getattr(self, f"{prefix}_max")
            if lo is not None and hi is not None and hi < lo:
                raise ValueError(
                    f"{prefix}_max must be >= {prefix}_min"
                )
        # Citations required if any quantitative claim is filled
        any_quantitative = any(
            getattr(self, f) is not None for f in _QUANTITATIVE_FIELDS
        )
        if any_quantitative and not self.sources:
            raise ValueError(
                "At least one source citation (with URL) is required when any "
                "quantitative trade-off field is set. Data quality rule: "
                "every quantitative claim must be sourced."
            )
        return self


class ActivityEntryCreate(ActivityEntryBase):
    pass


class ActivityEntryUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=300)
    summary: str | None = Field(default=None, max_length=1000)
    content: str | None = Field(default=None, min_length=1, max_length=40000)
    district: str | None = Field(default=None, max_length=100)
    capital_inr_min: int | None = Field(default=None, ge=0)
    capital_inr_max: int | None = Field(default=None, ge=0)
    time_to_revenue_months_min: int | None = Field(default=None, ge=0, le=600)
    time_to_revenue_months_max: int | None = Field(default=None, ge=0, le=600)
    land_required_acres_min: float | None = Field(default=None, ge=0)
    land_required_acres_max: float | None = Field(default=None, ge=0)
    difficulty: Difficulty | None = None
    market_demand_local: MarketDemandBand | None = None
    market_demand_state: MarketDemandBand | None = None
    market_demand_country: MarketDemandBand | None = None
    market_demand_international: MarketDemandBand | None = None
    sources: list[SourceCitation] | None = None


class _ActivityRef(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    name_en: str
    domain: ActivityDomain


class ActivityEntryResponse(BaseModel):
    id: uuid.UUID
    activity: _ActivityRef
    author: UserSummary
    district: str | None
    title: str
    summary: str | None
    content: str
    capital_inr_min: int | None
    capital_inr_max: int | None
    time_to_revenue_months_min: int | None
    time_to_revenue_months_max: int | None
    land_required_acres_min: float | None
    land_required_acres_max: float | None
    difficulty: Difficulty | None
    market_demand_local: MarketDemandBand | None
    market_demand_state: MarketDemandBand | None
    market_demand_country: MarketDemandBand | None
    market_demand_international: MarketDemandBand | None
    sources: list[SourceCitation]
    agent_review_status: AgentReviewStatus
    publish_status: EntryPublishStatus
    endorsement_count: int
    comment_count: int
    my_endorsement: bool = False
    created_at: datetime
    updated_at: datetime


class EndorsementToggleResponse(BaseModel):
    entry_id: uuid.UUID
    endorsed: bool
    endorsement_count: int


class EntryCommentCreate(BaseModel):
    content: str = Field(min_length=1, max_length=4000)


class EntryCommentResponse(BaseModel):
    id: uuid.UUID
    entry_id: uuid.UUID
    content: str
    author: UserSummary
    created_at: datetime


# --- Compare aggregator ---------------------------------------------------------


class ActivityComparisonRow(BaseModel):
    activity: ActivityResponse
    entry_count: int
    capital_inr_min: int | None  # min across published entries
    capital_inr_max: int | None  # max across published entries
    time_to_revenue_months_min: int | None
    time_to_revenue_months_max: int | None
    land_required_acres_min: float | None
    land_required_acres_max: float | None
    dominant_difficulty: Difficulty | None  # mode across entries
    dominant_market_demand_state: MarketDemandBand | None


class ActivityCompareResponse(BaseModel):
    rows: list[ActivityComparisonRow]
    note: str = (
        "Aggregated from published community entries. Numbers are "
        "lower-/upper-bound across entries, not authoritative single values. "
        "See individual entries for sourced detail."
    )
