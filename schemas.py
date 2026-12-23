
import re
from datetime import date as Date
from decimal import Decimal
from typing import Any, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, StrictStr, field_validator


SCHEMA_VERSION = "2.0"


Category = Literal[
    "Room",
    "Pharmacy",
    "Lab",
    "Procedure",
    "Consultation",
    "Consumables",
    "Other",
]

CheckCode = Literal["C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8"]
FlagKind = Literal["calc", "clarify"]
FlagSeverity = Literal["high", "review"]


def validate_money(value: Optional[str]) -> Optional[str]:
    """Money values must be strings with exactly two decimal places."""
    if value is None:
        return None

    if not isinstance(value, str) or not re.fullmatch(r"-?\d+\.\d{2}", value):
        raise ValueError('Money must look like "1500.00"')

    return value


class Item(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: StrictStr
    category: Optional[Category] = None
    description: StrictStr
    date: Optional[Date] = None
    qty: Optional[Decimal] = Field(default=None, ge=0)
    unit_rate: Optional[StrictStr] = None
    amount: Optional[StrictStr] = None
    confidence: float = Field(ge=0.0, le=1.0)

    @field_validator("unit_rate", "amount")
    @classmethod
    def validate_item_money(cls, value):
        return validate_money(value)


class Bill(BaseModel):
    model_config = ConfigDict(extra="forbid")

    hospital: Optional[StrictStr] = None
    bill_no: Optional[StrictStr] = None
    admission_date: Optional[Date] = None
    discharge_date: Optional[Date] = None

    items: list[Item] = Field(default_factory=list)

    subtotal: Optional[StrictStr] = None
    discount: Optional[StrictStr] = None
    tax: Optional[StrictStr] = None
    grand_total: Optional[StrictStr] = None
    advance: Optional[StrictStr] = None
    balance: Optional[StrictStr] = None

    @field_validator(
        "subtotal",
        "discount",
        "tax",
        "grand_total",
        "advance",
        "balance",
    )
    @classmethod
    def validate_bill_money(cls, value):
        return validate_money(value)


class Flag(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: StrictStr
    check: CheckCode
    kind: FlagKind
    severity: FlagSeverity

    item_ids: list[StrictStr] = Field(default_factory=list)

    review_amount: Optional[StrictStr] = None
    review_amount_display: Optional[StrictStr] = None
    counted_amount: Optional[StrictStr] = None
    counted_amount_display: Optional[StrictStr] = None

    related_flag_ids: list[StrictStr] = Field(default_factory=list)
    params: dict[str, Any] = Field(default_factory=dict)

    message: StrictStr
    calculation: list[StrictStr] = Field(default_factory=list)

    @field_validator(
        "review_amount",
        "review_amount_display",
        "counted_amount",
        "counted_amount_display",
    )
    @classmethod
    def validate_flag_money(cls, value):
        return validate_money(value)


class Warning(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: StrictStr
    item_id: Optional[StrictStr] = None
    field: Optional[StrictStr] = None


class AuditSummary(BaseModel):
    model_config = ConfigDict(extra="forbid")

    items_checked: int = Field(ge=0)
    flag_count: int = Field(ge=0)
    calc_total: StrictStr
    clarify_total: StrictStr


class AuditResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    bill_hash: StrictStr
    rules_version: StrictStr
    summary: AuditSummary
    flags: list[Flag] = Field(default_factory=list)


class ErrorBody(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: StrictStr
    message_key: StrictStr
    details: Optional[dict[str, Any]] = None


class ErrorEnvelope(BaseModel):
    model_config = ConfigDict(extra="forbid")

    error: ErrorBody
