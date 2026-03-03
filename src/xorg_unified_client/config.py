"""Configuration du XorgUnifiedClient."""

from dataclasses import dataclass
from pathlib import Path

import tomllib


@dataclass(frozen=True)
class ConfigClient:
    id: str = "unified-client-1"

@dataclass(frozen=True)
class ConfigAuth:
    url: str = "http://localhost:8006"

@dataclass(frozen=True)
class ConfigBusInput:
    url: str = "http://localhost:8002"

@dataclass(frozen=True)
class ConfigRegistry:
    url: str = "http://localhost:8001"

@dataclass(frozen=True)
class ConfigCallback:
    port_base: int = 9000

@dataclass(frozen=True)
class ConfigAudio:
    mode: str = "PUSH_TO_TALK"
    cache_dir: str = "cache/audio"

@dataclass(frozen=True)
class ConfigUnifiedClient:
    client: ConfigClient = None
    auth: ConfigAuth = None
    bus_input: ConfigBusInput = None
    registry: ConfigRegistry = None
    callback: ConfigCallback = None
    audio: ConfigAudio = None

    def __post_init__(self):
        object.__setattr__(self, "client", self.client or ConfigClient())
        object.__setattr__(self, "auth", self.auth or ConfigAuth())
        object.__setattr__(self, "bus_input", self.bus_input or ConfigBusInput())
        object.__setattr__(self, "registry", self.registry or ConfigRegistry())
        object.__setattr__(self, "callback", self.callback or ConfigCallback())
        object.__setattr__(self, "audio", self.audio or ConfigAudio())


def charger_config(chemin: Path | None = None) -> ConfigUnifiedClient:
    if chemin is None:
        chemin = Path(__file__).resolve().parent.parent.parent / "config.toml"
    if not chemin.exists():
        return ConfigUnifiedClient()
    with open(chemin, "rb") as f:
        data = tomllib.load(f)
    return ConfigUnifiedClient(
        client=ConfigClient(**data.get("client", {})),
        auth=ConfigAuth(**data.get("auth", {})),
        bus_input=ConfigBusInput(**data.get("bus_input", {})),
        registry=ConfigRegistry(**data.get("registry", {})),
        callback=ConfigCallback(**data.get("callback", {})),
        audio=ConfigAudio(**data.get("audio", {})),
    )
