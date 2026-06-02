import MetaTrader5 as mt5
import os
import sys
import json
import time

from data.loaders.mt5_loader import MT5Loader
from strategies.session_strategy import SessionStrategy
from core.utils.comm import Utils

REFRESH_INTERVAL = 60

class XMeta:
    def __init__(self):
        config =self.load_config()
        self.symbol=config["symbol"]
        self.lost=config["lost"]
        #self.symbol='XAGUSD'
        if not mt5.initialize(login=int(config["account"]), server=config['server'],password=config['password']):
            print("登陆失败，错误提示：",mt5.last_error())
            os.system("pause")


    def load_config(self):
        app_path = os.path.abspath(os.path.dirname(sys.executable)) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.abspath(__file__))
        config_path = os.path.join(app_path, '../configs/live.json')
        with open(config_path, "r") as f:
            return json.load(f)

    def main_loop(self):
        try:
            loader = MT5Loader(self.symbol)
            df_h1 = loader.fetch_data(mt5.TIMEFRAME_H1, 24*15)
            df_d1 = loader.fetch_data(mt5.TIMEFRAME_D1, 60)
            df_w1 = loader.fetch_data(mt5.TIMEFRAME_W1, 12)

            strategy = SessionStrategy()

            while True:
                df_h1=loader.concat_df(df_h1,mt5.TIMEFRAME_H1)
                df_d1=loader.concat_df(df_d1,mt5.TIMEFRAME_D1)
                df_w1=loader.concat_df(df_w1,mt5.TIMEFRAME_W1)
                positions = loader.get_positions()
                Utils.clear_screen()

                strategy.run(df_h1=df_h1,df_d1=df_d1,df_w1=df_w1,pos=positions)


                time.sleep(REFRESH_INTERVAL)

        except KeyboardInterrupt:
            print("监控已手动停止")
        finally:
            mt5.shutdown()

if __name__=="__main__":

    meta=XMeta()
    meta.main_loop()
