# import public packages
import os
from datetime import datetime
import logging
import time
from decimal import Decimal

# import third-party packages
import numpy as np
import pandas as pd
from dotenv import load_dotenv
from binance.client import Client

# import private packages
from exception import Order_Execution_Error, Executor_Exception

class Binance_executor():
    def __init__(self, symbol="BTCUSDC", is_testnet=True):
        load_dotenv()
        if is_testnet:
            self._api_key = os.environ['BINANCE_API_TEST']
            self.__api_secret = os.environ['BINANCE_SECRET_TEST']
        else:
            self._api_key = os.environ['BINANCE_API_KEY']
            self.__api_secret = os.environ['BINANCE_SECRET_KEY']
        self.symbol = symbol
        self.is_testnet = is_testnet
        self.client = Client(self._api_key, self.__api_secret, testnet=is_testnet)

        self.info = self.client.get_symbol_info(self.symbol)
        for f in self.info["filters"]:
            if f["filterType"] == "PRICE_FILTER":
                self.tick_size = float(f["tickSize"]) # precision for price
            if f['filterType'] == 'LOT_SIZE':
                self.step_size = float(f['stepSize']) # precision for qty
        self.base_asset = self.info["baseAsset"]
        self.base_quote = self.info["quoteAsset"]

        logging.info("Binance_excuter initialized for {} on {}.".format(symbol, "TestNet" if is_testnet else "MainNet"))

    def execute(self, quantity: float, target_price: float, operation: str="HOLD", type: str="MARKET", timeInForce: str="GTC", max_slippage: float=0.003):
        if operation == "HOLD" or operation not in ["BUY", "SELL"]:
            return {"success": False, "info": "operation: "+operation}
        if type not in ["LIMIT", "MARKET"]:
            raise TypeError("Wrong type input.")
        if type == "LIMIT" and timeInForce not in ["GTC", "IOC", "FOK"]:
            raise TypeError("LIMIT order should have valid timeInForce")
        params = {
            "symbol": self.symbol,
            "side": operation,
            "type": type,
            "quantity": f'{quantity:.5f}'
        }
        if type == "MARKET":
            # Check the slippage allowed
            tk = self.client.get_orderbook_ticker(symbol=self.symbol)
            best_bid_price = float(tk["bidPrice"])
            best_ask_price = float(tk["askPrice"])
            if self.check_slippage_acceptable(operation, best_bid_price, best_ask_price, target_price, max_slippage):
                logging.info(f"[{operation}] Placing {type} order of {params['quantity']} {self.base_asset}")
                return {"success": True, "info": self.client.create_order(**params)}
            else:
                return {"success": False, "info": "Slippage reason"}
        if type == "LIMIT":
            params["timeInForce"] = timeInForce
            params["price"] = round(target_price/self.tick_size)*self.tick_size # LIMIT orders do not need to consider the slippage
        logging.info(f"[{operation}] Placing {type} order of {params['quantity']} {self.base_asset}")
        return {"success": True, "info": self.client.create_order(**params)}

    def check_slippage_acceptable(self, operation, best_bid, best_ask, target_price, max_slippage):
        if operation == "BUY":
            return best_ask <= target_price * (1 + max_slippage)
        elif operation == "SELL":
            return best_bid >= target_price * (1 - max_slippage)
        return False

    def get_best_prices(self):
        tk = self.client.get_orderbook_ticker(symbol=self.symbol)
        return float(tk["bidPrice"]), float(tk["askPrice"])

    def is_success_execution(self, orderId):
        f = self.client.get_order(symbol=self.symbol, orderId=orderId)
        if f["status"] == "FILLED":
            return True, f
        return False, None

    def get_balance(self) -> dict:
        balance = {}
        acc_info = self.client.get_account()
        for f in acc_info["balances"]:
            if f["asset"] in {self.base_asset, self.base_quote}:
                balance[f["asset"]] = float(f["free"])
        return balance

    def get_recent_trades(self, limit=5):
        return self.client.get_my_trades(symbol=self.symbol, limit=limit)

    def cancel_order(self, orderId) -> bool:
        self.client.cancel_order(symbol=self.symbol, orderId=orderId)
        return True
    
    def cancel_all_orders(self) -> bool:
        for o in self.client.get_open_orders(symbol=self.symbol):
            self.cancel_order(o["orderId"])
        return True

    def get_kline_data(self, interval: str="1h", limit=200) -> pd.DataFrame:
        data = self.client.get_klines(symbol=self.symbol, interval=interval, limit=limit)
        columns = ['open_time', 'open_price', 'high_price', 'low_price', 'close_price', 'volume', 'close_time', 'quote_asset_volume', 'number_of_trades', 'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore']
        df = pd.DataFrame(data, columns=columns)
        # df.drop(columns=['ignore'], inplace=True)
        df['open_time'] = pd.to_datetime(df['open_time'], unit='ms')
        df['close_time'] = pd.to_datetime(df['close_time'], unit='ms')
        numeric_columns = ['open_price', 'high_price', 'low_price', 'close_price', 'volume', 'quote_asset_volume', 'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume']
        df[numeric_columns] = df[numeric_columns].astype(float)
        return df
    
# End of file