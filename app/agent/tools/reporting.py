from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from pydantic import BaseModel, ConfigDict, Field


class GetExpiringLeasesArgs(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    property_id: int | None = Field(default=None, gt=0)
    days: int = Field(default=30, gt=0, le=365)


class ExpiringLease(BaseModel):
    lease_id: int
    property_id: int
    property_name: str
    unit_label: str
    expiration_date: date
    days_remaining: int


class GetExpiringLeasesResult(BaseModel):
    leases: list[ExpiringLease]
    total_count: int


async def get_expiring_leases(
    args: GetExpiringLeasesArgs,
) -> GetExpiringLeasesResult:
    today = datetime.now(ZoneInfo("America/Indiana/Indianapolis")).date()
    cutoff_date = today + timedelta(days=args.days)

    leases = [
        ExpiringLease(
            lease_id=1,
            property_id=1,
            property_name="The Olivia",
            unit_label="102",
            expiration_date=today + timedelta(days=15),
            days_remaining=15,
        ),
        ExpiringLease(
            lease_id=2,
            property_id=1,
            property_name="The Olivia",
            unit_label="202",
            expiration_date=today + timedelta(days=45),
            days_remaining=45,
        ),
        ExpiringLease(
            lease_id=3,
            property_id=2,
            property_name="The Alexandria",
            unit_label="306",
            expiration_date=today + timedelta(days=75),
            days_remaining=75,
        ),
    ]

    leases = [
        lease for lease in leases if today <= lease.expiration_date <= cutoff_date
    ]

    if args.property_id is not None:
        leases = [lease for lease in leases if lease.property_id == args.property_id]

    return GetExpiringLeasesResult(
        leases=leases,
        total_count=len(leases),
    )
