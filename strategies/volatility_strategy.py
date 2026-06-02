from nautilus_trader.trading.strategy import Strategy
from nautilus_trader.trading.config import StrategyConfig

from nautilus_trader.model.data import BarType
from datetime import timedelta
import pandas as pd

class SessionStrategyConfig(StrategyConfig):
    instrument_id: str
    bar_type: BarType


class SessionStrategy(Strategy):

    def __init__(self, config: SessionStrategyConfig):
        super().__init__(config)

        self.instrument_id = config.instrument_id
        self.bar_type = config.bar_type

        self.latest_close = None

        self.bar_rows = []

    def _on_history_hour_complete(self, request_id):
        df = pd.DataFrame(self.bar_rows)
        df=self.fit_df(df)

   

        print(df)

    def fit_df(self,df):
        df["hour"] = df["datetime"].dt.hour
        df["date"] = df["datetime"].dt.date
        df['range'] =  df['high'] - df['low']
        df['mid'] = df['range']/2
        df['avg'] =df['range']/ 2+df['low']
        df['pos'] = (df['close'] - df['low'])/df['range']
        #df["session"] =  df["datetime"].dt.hour.apply(Utils.get_session)

        return df 
    
    
    def on_historical_data(self, bar):
        

        self.bar_rows.append({
      "datetime": pd.to_datetime(
            bar.ts_event,
            unit="ns",
            utc=True,
        ),
        "open": float(bar.open),
        "high": float(bar.high),
        "low": float(bar.low),
        "close": float(bar.close),

        })

       


    def on_start(self):

        weekly_bar_type = BarType.from_str("XAUUSD.IBCMDTY-1-WEEK-BID-EXTERNAL")
        daily_bar_type = BarType.from_str("XAUUSD.IBCMDTY-1-DAY-BID-EXTERNAL")
        hour_bar_type = BarType.from_str("XAUUSD.IBCMDTY-1-HOUR-BID-EXTERNAL")

        #self.request_bars(weekly_bar_type,start=self.clock.utc_now() - timedelta(days=7*12))
        # self.request_bars(daily_bar_type,start=self.clock.utc_now() - timedelta(days=60))
        self.request_bars(hour_bar_type,start=self.clock.utc_now() - timedelta(days=21),callback=self._on_history_hour_complete)


        self.subscribe_bars(self.bar_type)

  

    def on_bar(self, bar):

        close_price = float(bar.close)

   
        self.latest_close = close_price


    def on_stop(self):
        self.log.info("SessionStrategy STOPPED")
        print(f"🧾 FINAL CLOSE: {self.latest_close}")