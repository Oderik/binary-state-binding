# Binary State Binding

A Home Assistant helper that mirrors an entity's binary on/off state to a controllable entity. No separate automation or virtual entity is needed.

This project is developed using vibe coding, with AI-assisted implementation guided by the maintainer.

## Installation

In HACS, add https://github.com/Oderik/binary-state-binding as a custom repository (Integration), download it and restart Home Assistant. Alternatively copy custom_components/binary_state_binding into your configuration directory and restart.

Go to Settings → Devices & services → Helpers → Create helper → Binary State Binding.

## Configuration

- Source: any entity with an on/off state, including binary sensors.
- Target: light, switch, input boolean, fan, automation, humidifier or siren.
- Invert: reverse on and off.
- Initial sync (default on): synchronize when Home Assistant starts or the entry reloads.
- Enforce (default off): correct manual target state changes.
- Unavailable source: keep target state (default), turn on or turn off.

Target recovery from an unavailable state triggers synchronization even when enforcement is off. Attribute-only changes are ignored. Commands are serialized per binding; rapid changes are coalesced to the latest state. Removing a binding does not change the target.

Multiple bindings may share a source; targets must be unique. Chained bindings are rejected to prevent loops between bindings. External automations can still conflict; avoid competing controllers, especially with enforcement enabled.

English and German translations are included. Initial experimental version 0.1.0, targeting Home Assistant 2026.11 or later. No runtime validation on a live Home Assistant instance yet.

MIT license.
