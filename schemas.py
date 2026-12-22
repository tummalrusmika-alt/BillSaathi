
import re
from datetime import date as Date
from typing import Any, Literal, Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictStr,
    field_validator,
)


SCHEMA_VERSION = "1.0"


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
    """Validate money strings with exactly two decimal places."""
    if value is None:
        return None

    if not re.fullmatch(r"-?\d+\.\d{2}", value):
        raise ValueError(
            "Money must be a string with exactly two decimal places, "
            'for example "1500.00"'
        )

    return value


class Item(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: StrictStr
    category: Category
    description: StrictStr
    date: Optional[Date] = None
    qty: Optional[float] = None
    unit_rate: Optional[StrictStr] = None
    amount: Optional[StrictStr] = None
    confidence: float = Field(ge=0.0, le=1.0)

    @field_validator("unit_rate", "amount")
    @classmethod
    def check_item_money(cls, value):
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
    def check_bill_money(cls, value):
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
        "counted_amount",
    )
    @classmethod
    def check_flag_money(cls, value):
        return validate_money(value)


class Warning(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: StrictStr
    item_id: Optional[StrictStr] = None
    field: Optional[StrictStr] = None


class ErrorBody(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: StrictStr
    message_key: StrictStr
    details: Optional[dict[str, Any]] = None


class ErrorEnvelope(BaseModel):
    model_config = ConfigDict(extra="forbid")

    error: ErrorBody
