from .auth import LoginRequest, MagicLinkRequest, TokenResponse
from .calc import (
    BatchCalcItem,
    BatchCalcRequest,
    BatchCalcResponse,
    CharterAircraftRequest,
    CharterFuelRequest,
    CharterPassengerRequest,
    CharterResponse,
    RouteCalcRequest,
    RouteCalcResponse,
)
from .common import Problem
from .inventory import (
    InventoryComputeResponse,
    InventoryCreate,
    InventoryDetail,
    InventorySummary,
    InventoryUploadPreview,
    InventoryVersionCreate,
    MappingDiffItem,
)
from .reference import AircraftRef, AirportRef, IcecVersionRef
from .transition import (
    ConversionCoefficientsRequest,
    ConversionCoefficientsResponse,
    RecalculateRequest,
    RecalculateResponse,
)

__all__ = [
    "LoginRequest",
    "MagicLinkRequest",
    "TokenResponse",
    "BatchCalcItem",
    "BatchCalcRequest",
    "BatchCalcResponse",
    "CharterAircraftRequest",
    "CharterFuelRequest",
    "CharterPassengerRequest",
    "CharterResponse",
    "RouteCalcRequest",
    "RouteCalcResponse",
    "Problem",
    "InventoryComputeResponse",
    "InventoryCreate",
    "InventoryDetail",
    "InventorySummary",
    "InventoryUploadPreview",
    "InventoryVersionCreate",
    "MappingDiffItem",
    "AircraftRef",
    "AirportRef",
    "IcecVersionRef",
    "ConversionCoefficientsRequest",
    "ConversionCoefficientsResponse",
    "RecalculateRequest",
    "RecalculateResponse",
]
