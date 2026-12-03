"""Tools for simulating page replacement policies."""

from .simulator import PageEvent, Policy, SimulationResult, simulate

__all__ = ["PageEvent", "Policy", "SimulationResult", "simulate"]