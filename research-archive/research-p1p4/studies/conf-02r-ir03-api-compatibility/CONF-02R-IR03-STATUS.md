# CONF-02R-IR03 — Frozen API Contract Compatibility Diagnosis

`HOLD_CONF_02R_TOOL_SCHEMA_API_INCOMPATIBLE`

- Probe A, minimal `gpt-5.6-luna`: `HTTP 200`
- Probe B, frozen top-level counter fields: `HTTP 200`
- Tool schemas accepted: `6 / 7`
- Rejected tool: `read`
- Sanitized provider classification: `invalid_request_error / invalid_function_parameters`
- Exact rejected parameter: `tools[0].parameters`
- Input-token counter calls: `9`
- Generation requests: `0`
- Calibration slots: `0`
- Formal tasks: `0`

The provider requires every property of a strict function schema to appear in `required`. The frozen `read` schema defines `revision`, `path`, `start_line`, and `line_count`, but requires only `revision` and `path`. All other frozen tool schemas were accepted individually.

This is localized to API schema encoding. No amendment was applied and calibration remains unauthorized.
