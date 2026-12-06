"""Validate source selection and reject invalid numeric readings."""
import asyncio
from types import SimpleNamespace
from unittest.mock import Mock
from custom_components.heatpump_forecast_optimizer import config_flow as cf
from custom_components.heatpump_forecast_optimizer.coordinator import HeatPumpForecastCoordinator


def test_readings():
    parse = HeatPumpForecastCoordinator._as_float
    for value in (None, "unknown", "NaN", "inf", "-inf"):
        assert parse(value) is None
    assert parse("-3.25") == -3.25
    assert parse(0) == 0


def test_setup_and_options():
    asyncio.run(check_setup())


async def check_setup():
    flow = cf.HeatPumpForecastOptimizerConfigFlow()
    data = {cf.CONF_WEATHER_ENTITY: "weather.house",
            cf.CONF_HEATING_OFFSET_ENTITY: "climate.offset",
            cf.CONF_DHW_ENTITY: "water_heater.tank",
            cf.CONF_ROOM_TEMP_ENTITY: "sensor.room"}
    entry = SimpleNamespace(entry_id="self", data=data, options={})
    options = flow.async_get_options_flow(entry)
    for current, step in ((flow, flow.async_step_user), (options, options.async_step_init)):
        current.hass = Mock()
        current.async_show_form = lambda **kwargs: kwargs
        current.async_create_entry = lambda **kwargs: kwargs
        assert "data_schema" in await step()
        current.hass.states.get.return_value = None
        assert (await step(data))["errors"]["base"] == "entity_not_found"
        current.hass.states.get.return_value = object()
        current.hass.config_entries.async_entries.return_value = [SimpleNamespace(entry_id="other", data=data, options={})]
        assert (await step(data))["errors"]["base"] == "already_configured"
        current.hass.config_entries.async_entries.return_value = [SimpleNamespace(entry_id="unrelated", data={}, options={})]
        assert (await step(data))["data"] == data
        current.hass.config_entries.async_entries.return_value = [entry] if current is options else []
        assert (await step(data))["data"] == data
