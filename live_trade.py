# import public packages
from datetime import datetime
import logging
import time

# import third-party packages
import requests
import pandas as pd
from binance.exceptions import BinanceAPIException, BinanceOrderException, BinanceRequestException

# import private packages
from exception import Order_Execution_Error
from binance_executor import Binance_executor
import strategy

class live_trade():
    def __init__(self, symbol: str="BTCUSDC", is_backtest: bool=True, is_testnet: bool=True, strategy_obj=None, config: dict={}):
        self.E = Binance_executor(is_testnet=is_testnet)
        if not strategy_obj:
            self.S = self.init_strategy(is_backtest=is_backtest, config=config)
        else:
            self.S = strategy_obj
            if hasattr(self.S, "initialize_on_data"):
                df_init = self.E.get_kline_data()
                self.S.initialize_on_data(df_init[:-1])
            if hasattr(self.S, "set_current_price"):
                self.S.set_current_price(*self.E.get_best_prices())
        self.history = pd.DataFrame(columns=["operation", "executed_price", "time", f"{self.E.base_asset}_balance", f"{self.E.base_quote}_balance"])
        print("live_trade instance created and initialized")
        self.last_init_hour = None

    def init_strategy(self, upper_bound=120000, lower_bound=100000, grid_size=800, config: dict=None, is_backtest=True, prefered_order_type="MARKET"):
        df = self.E.get_kline_data()
        current_price = df["close_price"].iloc[-1]
        S = strategy.signal_weighted_grid_strategy(upper_bound=upper_bound, lower_bound=lower_bound, grid_size=grid_size, current_price=current_price, config=config, is_backtest=is_backtest, prefered_order_type=prefered_order_type)
        S.initialize_on_data(df.iloc[:-1])
        S.set_current_price(*self.E.get_best_prices())
        return S

    def main_loop(self):
        while True:
            try:
                now = datetime.now()
                if now.minute == 1 and (self.last_init_hour != now.hour):
                    df = self.E.get_kline_data(interval="1h", limit=199)
                    self.S.initialize_on_data(df)
                    self.last_init_hour = now.hour
                    logging.info(f"[{now}] strategy re-initialized for new hour")
                else:
                    df = self.E.get_kline_data(interval="1m", limit=2)

                current_price = df["close_price"].iloc[-1]
                decision = self.S.on_data_live(current_price)
                quantity = decision["trade_volume"]
                target_price = decision["target_price"]
                operation = decision["operation"]

                if operation != "HOLD":
                    exe_result = self.E.execute(quantity, target_price, operation)

                    if exe_result["success"]:
                        # Get orderId
                        orderId = exe_result["info"]["orderId"]
                        # Check order success
                        is_success, order = self.E.is_success_execution(orderId)
                        if is_success:
                            exe_quote = float(order['cummulativeQuoteQty'])
                            exe_quantity = float(order['executedQty'])
                            if exe_quantity == 0:
                                logging.debug('live_trade.main_loop(). Somehow the quantity of order {} is 0! Error!, cannot compute order price'.format(orderId))
                                raise Order_Execution_Error('live_trade.main_loop(). Somehow the quantity of order {} is 0! Error!, cannot compute order price'.format(orderId))
                            exe_final_price = exe_quote / exe_quantity
                            self.S.update_next_grid_lines(exe_final_price, operation)
                            logging.info(f"[{operation}] executed at {order['price']} for quantity {quantity}, time: {datetime.now().isoformat()}")
                            self.log_trade(operation, exe_final_price, decision["decision_time"])

                logging.info("{}: operation {} at price {}.".format(decision["decision_time"], operation, target_price if target_price else current_price))

                time.sleep(10)

            except (requests.exceptions.RequestException, BinanceRequestException) as e:
                logging.warning("Network-related error: {}. Sleep 30 seconds.".format(e))
                logging.warning("Remeber to improve the functions with safe connection mode.")
                time.sleep(30)
            
            except (BinanceAPIException, BinanceOrderException) as e:
                logging.error("Error: {}".format(e))
                raise

            except Exception as e:
                logging.error("Error: {}".format(e))
                raise

    def log_trade(self, operation, price, decision_time):
        balances = self.E.get_balance()
        record = {
            "operation": operation,
            "executed_price": float(price),
            "time": decision_time,
            f"{self.E.base_asset}_balance": balances.get(self.E.base_asset, 0),
            f"{self.E.base_quote}_balance": balances.get(self.E.base_quote, 0)
        }
        self.history = pd.concat([self.history, pd.Series(record)], ignore_index=True)
        self.history.to_csv("history_log.csv", index=False)
        return None