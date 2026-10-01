from typing import Any, Dict

class Defaults:
    def __init__(self):
        self.values: Dict[str, Any] = {
            "customs": {
                "default_port_of_entry": "Border_Bazargan",
                "default_customs_regime": "Definitive_Import",
                "declaration_validity_days": 30,
            },
            "tms": {
                "default_vehicle_type": "Trailer_TIR",
                "transit_buffer_hours": 12,
            },
            "accounting": {
                "exchange_rate_source": "SANA",
                "vat_rate_percent": 10.0,
            }
        }

    def get(self, section: str, key: str, default: Any = None) -> Any:
        return self.values.get(section, {}).get(key, default)

defaults = Defaults()
