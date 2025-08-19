# import public packages
import logging

# import private packages
import live_trade
import strategy_factory

def main():
    ST = strategy_factory.create_strategy("SWDEMO_STRATGS")
    TRADE = live_trade.live_trade(is_backtest=False, is_testnet=True, strategy_obj=ST)
    TRADE.main_loop()
    return True

if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG, format="%(asctime)s - %(levelname)s - %(message)s", handlers=[logging.StreamHandler(),logging.FileHandler("log/run.log")])
    main()

# end of file