---
phase: 46-destinos-externos
status: passed
verified: 2026-12-08
---

# Phase 46 — Verificación

## Criterios de éxito (ROADMAP)

| # | Criterio | Resultado | Evidencia |
|---|---|---|---|
| 1 | "Probar conexión" distingue credenciales inválidas, sitio inaccesible y REST API desactivada | ✅ | `test_check_invalid_credentials`, `test_check_unreachable`, `test_check_rest_disabled`, `test_check_pretty_permalinks_hint`, `test_connection_failures_are_distinguished`, `test_connection_unreachable`, E2E `test_create_destination_and_test_connection` |
| 2 | La credencial no aparece en HTML, logs ni respuestas JSON | ✅ | `test_create_encrypts_credential_and_never_shows_it`, `test_rerender_after_error_does_not_echo_credential`, `test_credential_not_in_logs`, `test_credential_not_in_json_endpoints`, `test_before_send_filters_secret_form_fields` |
| 3 | URLs internas o no HTTPS rechazadas (SSRF) | ✅ | `test_validate_base_url_rejects_unsafe` (26 casos), `test_resolve_public_ips_*`, `test_pinned_client_rejects_dns_to_private_ip`, `test_ssrf_urls_rejected` |

## Requisitos

| ID | Estado | Dónde |
|---|---|---|
| DEST-01 | ✅ | `models/destination.py`, migración `h46destinations01` |
| DEST-02 | ✅ | `utils/destinations/crypto.py`, `views/destinations.py`, filtro de Sentry |
| DEST-03 | ✅ | `views/destinations.py`, `utils/destinations/wordpress.py` |
| DEST-04 | ✅ | `utils/destinations/net.py`, `utils/destinations/http.py` |

## Suite

469 passed, 20 deselected · E2E 11 passed · Pyright strict 0 errores. No se ha probado contra un WordPress real.
