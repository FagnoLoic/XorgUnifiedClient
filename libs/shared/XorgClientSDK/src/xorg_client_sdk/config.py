"""Configuration du XorgClientSDK."""

from dataclasses import dataclass
from pathlib import Path

import tomllib


@dataclass(frozen=True)
class ConfigRegistry:
    url: str = "http://localhost:8001"

@dataclass(frozen=True)
class ConfigBusInput:
    url: str = "http://localhost:8002"
    timeout_requete: int = 30

@dataclass(frozen=True)
class ConfigAuth:
    url: str = "http://localhost:8006"

@dataclass(frozen=True)
class ConfigCallback:
    port_base: int = 9000

@dataclass(frozen=True)
class ConfigSubClient:
    registry: ConfigRegistry = None
    bus_input: ConfigBusInput = None
    auth: ConfigAuth = None
    callback: ConfigCallback = None

    def __post_init__(self):
        object.__setattr__(self, "registry", self.registry or ConfigRegistry())
        object.__setattr__(self, "bus_input", self.bus_input or ConfigBusInput())
        object.__setattr__(self, "auth", self.auth or ConfigAuth())
        object.__setattr__(self, "callback", self.callback or ConfigCallback())


def charger_config(chemin: Path | None = None) -> ConfigSubClient:
    if chemin is None:
        chemin = Path(__file__).resolve().parent.parent.parent / "config.toml"
    if not chemin.exists():
        return ConfigSubClient()
    with open(chemin, "rb") as f:
        data = tomllib.load(f)
    return ConfigSubClient(
        registry=ConfigRegistry(**data.get("registry", {})),
        bus_input=ConfigBusInput(**data.get("bus_input", {})),
        auth=ConfigAuth(**data.get("auth", {})),
        callback=ConfigCallback(**data.get("callback", {})),
    )
