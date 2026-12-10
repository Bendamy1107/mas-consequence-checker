"""mascheck: verifying security properties and attack-consequence pathways in a multi-agent cyber-physical system."""

from .model import Config, State
from .checker import PROPERTIES, check

__all__ = ["Config", "State", "PROPERTIES", "check"]
