# Q_Trader

A lightweight trading framework built on top of the Binance API, focusing on the **execution layer** and a clean plug-in mechanism for strategies.

This project is an iterative prototype project, and is intended primarily for personal learning and practice purposes.

## Features

- Execution layer for Binance (`binance_executor.py`)
  - MARKET & LIMIT orders with slippage check
  - Balance queries, open orders management, trade history
  - Kline data retrieval as Pandas DataFrame

- **Trading module** (`live_trade.py`)
  - Minimal live/backtest container to connect strategy decisions with order execution
  - Maintains execution history (`history_log.csv`)
  - Periodic re-initialization logic for strategies

- **Strategy Factory** (`strategy_factory.py`)
  - Provides an interface to register or load strategies
  - Includes a placeholder `demo_strategy` (a simple public demo will be released soon, probably moving-average crossover)
  - Proprietary strategies (e.g., SWGS, EURPA) are **not included**

- **Quick Start Demo** (`run_demo.py`)
  - Example entrypoint showing how to plug in a strategy from the factory
  - Safe to run with only the open-sourced components

## Project Status

This project is a **working prototype**.

The execution layer was originally designed to satisfy the requirements of my own proprietary strategies. As such, robustness and generalization (e.g. precision handling, filter checks, broader error handling) are being continuously improved.

**Known Limitations (to be improved)**:
- Precision & filter checks (tick size, lot size, min notional).
- More robust exception handling and retry with backoff.
- Better separation of executor and strategy modules.
- Graceful shutdown and resource cleanup in live mode.

These limitations are well understood and part of my planned improvements. Despite this, the current version is already functional for demo and research use.


## About Strategy Module

This repository only provides the infrastructure layer. My proprietary strategies are not open-sourced, as they may still retain potential profitability.

For demonstration purposes:
- `strategy_factory.py` includes a placeholder `demo_strategy`, which will soon be replaced with a minimal open example (probably moving-average crossover).
- Users are encouraged to implement their own strategies and register them via the factory.

| Strategy Name | Status                | Note                                  |
|---------------|-----------------------|---------------------------------------|
| DEMO_STRAT    | Demo (comming soon)   | Probably moving-average crossover     |
| SWGS          | Proprietary           | Signal-weighted grid (private)        |
| MR-Grid       | Proprietary           | Mean-reversion grid variant (private) |
| EURPA         | Proprietary           | Parity-based arb variant (private)    |

## Getting Started

 Prepare a `.env` file with your Binance API keys:
```bash
BINANCE_API_TEST=your_testnet_key
BINANCE_SECRET_TEST=your_testnet_secret
BINANCE_API_KEY=your_mainnet_key
BINANCE_SECRET_KEY=your_mainnet_secret
```

> **WARNING: Never commit or share your API keys. Treat them as sensitive secrets.**  
It is **strongly recommended** to first run this project on the **[Binance Testnet](https://testnet.binance.vision/)** before live trading on the mainnet.

Run the demo:
```bash
python run_demo.py
```

# Disclaimer

This code is provided for educational and research purposes only. Use at your own risk when connecting to live trading environments.

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.