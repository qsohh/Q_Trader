import logging
from datetime import datetime

# Try to import proprietary strategies if present
try:
    import strategy  # your private strategies, e.g. SWGS, EURPA
except ImportError:
    strategy = None
    logging.warning("No proprietary strategies found (strategy.py not available).")

def create_strategy(name: str, **kwargs):
    if name.upper() == "DEMO_STRAT":
        # TODO: A simple demo strategy will be released here soon.
        raise NotImplementedError("Demo strategy is coming soon.")
        return demo_strategy(**kwargs)
    elif name.upper() == "SWGS":
        # Proprietary strategy, not included in the open-source release.
        raise NotImplementedError("SWGS is proprietary and not open-sourced.")
    elif name.upper() == "EURPA":
        # Proprietary strategy, not included in the open-source release.
        raise NotImplementedError("EURPA is proprietary and not open-sourced.")
    else:
        raise ValueError(f"Unknown strategy {name}")

def demo_strategy():
    def __init__(self):
        raise NotImplementedError("Demo strategy is coming soon.")

    def initialize_on_data(self, df):
        self.df = df

    def generate_signal(self, current_price, df):
        # minimal placeholder: always HOLD
        return {
            "operation": "HOLD",
            "target_price": None,
            "trade_volume": 0,
            "decision_time": datetime.now().isoformat()
        }