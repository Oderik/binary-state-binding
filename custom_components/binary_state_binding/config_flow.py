"""Configuration flow for Binary State Binding."""
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector

DOMAIN = "binary_state_binding"
TARGET_DOMAINS = ["light", "switch", "input_boolean", "fan", "automation", "humidifier", "siren"]


def schema(defaults):
    return vol.Schema({
        vol.Required("source"): selector.EntitySelector(
            selector.EntitySelectorConfig()
        ),
        vol.Required("target"): selector.EntitySelector(
            selector.EntitySelectorConfig(domain=TARGET_DOMAINS)
        ),
        vol.Required("invert", default=False): selector.BooleanSelector(),
        vol.Required("initial_sync", default=True): selector.BooleanSelector(),
        vol.Required("enforce", default=False): selector.BooleanSelector(),
        vol.Required("unavailable", default="ignore"): selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=["ignore", "off", "on"], translation_key="unavailable",
                mode=selector.SelectSelectorMode.DROPDOWN
            )
        ),
    })


def validate(hass, data, entry_id=None):
    if data["source"] == data["target"]:
        return {"base": "same_entity"}
    source = hass.states.get(data["source"])
    if source and source.state not in ("on", "off", "unknown", "unavailable"):
        return {"source": "not_binary"}
    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.entry_id == entry_id:
            continue
        config = {**entry.data, **entry.options}
        if config["target"] == data["target"]:
            return {"target": "target_in_use"}
        if config["target"] == data["source"] or config["source"] == data["target"]:
            return {"base": "chained_binding"}
    return {}


class BinaryStateBindingConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            errors = validate(self.hass, user_input)
            if not errors:
                data = dict(user_input)
                name = data.pop("name")
                return self.async_create_entry(title=name, data=data)
        form = vol.Schema({vol.Required("name"): selector.TextSelector()}).extend(schema({}).schema)
        return self.async_show_form(
            step_id="user", data_schema=self.add_suggested_values_to_schema(form, user_input or {}),
            errors=errors
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return BindingOptionsFlow()


class BindingOptionsFlow(config_entries.OptionsFlowWithReload):
    async def async_step_init(self, user_input=None):
        errors = {}
        if user_input is not None:
            errors = validate(self.hass, user_input, self.config_entry.entry_id)
            if not errors:
                return self.async_create_entry(title="", data=user_input)
        defaults = {**self.config_entry.data, **self.config_entry.options}
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(schema(defaults), user_input or defaults),
            errors=errors
        )
