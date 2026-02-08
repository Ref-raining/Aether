"""
/v1/geo — GeoIP location resolver.
"""

from fastapi import APIRouter, Request

from app.schemas import GeoLocateResponse

router = APIRouter(prefix="/v1/geo", tags=["geo"])


@router.get("/locate", response_model=GeoLocateResponse)
async def geo_locate(request: Request):
    """
    Resolve the caller's IP to lat/lon.

    In production this would use geoip2 with a MaxMind database.
    For demo purposes we return a mock location (Tokyo Tower).
    """
    client_ip = request.client.host if request.client else "127.0.0.1"

    # ── Mock GeoIP lookup ─────────────────────────
    # In production, uncomment the geoip2 block below:
    #
    # import geoip2.database
    # reader = geoip2.database.Reader('/path/to/GeoLite2-City.mmdb')
    # resp = reader.city(client_ip)
    # return GeoLocateResponse(
    #     ip=client_ip,
    #     lat=resp.location.latitude,
    #     lon=resp.location.longitude,
    #     city=resp.city.name,
    #     country=resp.country.name,
    # )

    return GeoLocateResponse(
        ip=client_ip,
        lat=35.6586,
        lon=139.7454,
        city="Tokyo",
        country="Japan",
    )
