"""Integration checks against the installed Home Assistant version."""
import importlib
import json
from pathlib import Path


def test_integration():
    root = Path("custom_components/heatpump_forecast_optimizer")
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["domain"] == root.name
    assert manifest["version"] and manifest["name"]
    for path in root.rglob("*.json"):
        json.loads(path.read_text(encoding="utf-8"))
    package = "custom_components." + root.name
    integration = importlib.import_module(package)
    assert callable(integration.async_setup_entry)
    if manifest.get("config_flow"):
        flow = importlib.import_module(package + ".config_flow")
        assert any(hasattr(cls, "async_step_user") for cls in vars(flow).values() if isinstance(cls, type))
    for platform in ("sensor", "binary_sensor", "switch", "button", "number", "select"):
        if (root / (platform + ".py")).is_file():
            importlib.import_module(package + "." + platform)


def test_heating_windows_across_midnight():
    from datetime import time
    from custom_components.heatpump_forecast_optimizer.coordinator import HeatPumpForecastCoordinator

    contains = HeatPumpForecastCoordinator._time_in_window
    assert contains(time(22), time(22), time(6))
    assert contains(time(0), time(22), time(6))
    assert not contains(time(6), time(22), time(6))
    assert not contains(time(12), time(22), time(6))
    assert contains(time(12), time(9), time(14))
