import pandas as pd
import MetaTrader5 as mt5

from core.utils.comm import Utils

class MT5Loader:

    def __init__(self, symbol):
        self.symbol = symbol

    def concat_df(self,old_df, timeframe):

        new_df = self.fetch_data(timeframe,2)

        df = pd.concat([old_df, new_df])

        # 按时间去重
        df = df.drop_duplicates(subset=["time"], keep="last")

        # 时间排序
        df = df.sort_values("time").reset_index(drop=True)

        return df    


    def fetch_data(self, timeframe, bars):
        """
        获取K线数据

        Parameters
        ----------
        timeframe : mt5.TIMEFRAME_*
        bars : int

        Returns
        -------
        pd.DataFrame
        """
        rates = mt5.copy_rates_from_pos(
            self.symbol,
            timeframe,
            0,
            bars
        )

        if rates is None or len(rates) == 0:
            return None

        df = pd.DataFrame(rates)

        df["datetime"] = pd.to_datetime(
            df["time"],
            unit="s",
            utc=True
        )

        df["hour"] = df["datetime"].dt.hour


        df["session"] = df["hour"].apply(
            Utils.get_session
        )

        df["date"] = df["datetime"].dt.date

        df["range"] = (
            df["high"] - df["low"]
        )

        df["mid"] = (
            df["range"] / 2
        )

        df["avg"] = (
            df["low"] + df["range"] / 2
        )

        df["pos"] = (
            (df["close"] - df["low"])
            / df["range"]
        )

        return df

    
    def get_positions(self):

        positions = mt5.positions_get(symbol=self.symbol)

        buy_volume = 0.0
        sell_volume = 0.0
        buy_weighted_price = 0.0
        sell_weighted_price = 0.0

        if positions is not None:
            for pos in positions:
                if pos.type == mt5.POSITION_TYPE_BUY:   # 多单
                    buy_volume += pos.volume
                    buy_weighted_price += pos.price_open * pos.volume

                elif pos.type == mt5.POSITION_TYPE_SELL:  # 空单
                    sell_volume += pos.volume
                    sell_weighted_price += pos.price_open * pos.volume

        total_volume = buy_volume + sell_volume
        net_volume = Utils.fmt_num(buy_volume,2) - Utils.fmt_num(sell_volume,2)  # 正数=多头占优，负数=空头占优

        # 计算均价（避免除零错误）
        buy_avg_price = buy_weighted_price / buy_volume if buy_volume > 0 else 0.0
        sell_avg_price = sell_weighted_price / sell_volume if sell_volume > 0 else 0.0

        # 多空比（>1 表示多头占优，<1 表示空头占优）
        long_short_ratio = (buy_volume / (sell_volume + 1e-9)) if sell_volume > 0 else float("inf") if buy_volume > 0 else 0.0

        return {
            "buy_volume": buy_volume,
            "sell_volume": sell_volume,
            "total_volume": total_volume,
            "net_volume": net_volume,
            "buy_avg_price": buy_avg_price,
            "sell_avg_price": sell_avg_price,
            "long_short_ratio": long_short_ratio,
            # "lost_price":self.lost_price,
            # "profit_rate":self.profit_rate
        }

