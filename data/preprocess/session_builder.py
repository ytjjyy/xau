from core.utils.comm import Utils
import numpy as np
import pandas as pd
from core.statistics.quantile import Quantile
class SessionBuilder:
    def __init__(self):
        
        pass

    def build_session(self, session,session_frame):

        session_node=session_frame.iloc[-1]
        session_prev=session_frame.iloc[-2]

        s_open=f"{session}_open"
        
        s_close=f"{session}_close"
        s_high=f"{session}_high"
        s_low=f"{session}_low"
        s_range=f"{session}_range"
        s_direction_label=f"{session}_direction_label"
        s_direction=f"{session}_direction"
        s_efficiency=f"{session}_efficiency"
        s_vol_code=f"{session}_vol_code"
        s_consumption=f"consumption"

        


        session_range_ref_prev=session_prev[s_range]

        session_range_ref_prev=Utils.fmt_num(session_range_ref_prev)

         

        s_open=session_node[s_open]
        s_close=session_node[s_close]
        s_high=session_node[s_high]
        s_low=session_node[s_low]
        s_range=session_node[s_range]
        s_direction_label=session_node[s_direction_label]
        s_direction=session_node[s_direction]  
        s_efficiency=session_node[s_efficiency] 

        s_vol_code=session_node[s_vol_code]

        s_consumption=session_node[s_consumption]

        s_vol_code=self.get_volatility_info(s_vol_code).get("desc","未知")
        consumption_desc=Utils.get_consumption_info(s_consumption).get("desc")

       

        s_session_cn = "亚洲" if session == "Asia" else "欧洲" if session == "Europe" else "美洲"

       

        s_ref_range=f"{session}_range"
        session_frame=session_frame.iloc[:-1]

        
   

        session_range_ref=session_frame[s_ref_range].quantile(0.8)

        session_range_ref_max=session_frame[s_ref_range].quantile(0.98)



        session_range_ref_avg=session_frame[s_ref_range].mean()
        session_range_ref=Utils.fmt_num(session_range_ref)


        s_efficiency=Utils.fmt_num(s_efficiency,1)
        s_open=Utils.fmt_num(s_open)
        s_close=Utils.fmt_num(s_close)
        s_high=Utils.fmt_num(s_high)
        s_low=Utils.fmt_num(s_low)
        s_range=Utils.fmt_num(s_range)
        s_direction=Utils.fmt_num(s_direction)

       
        session_range_ref_avg=Utils.fmt_num(session_range_ref_avg)


        s_direction_label=Utils.color_text("涨","green") if s_direction_label.upper()=="UP" else Utils.color_text("跌","red")

        session_avg=s_high+s_low
        session_avg=session_avg/2

        session_avg=Utils.fmt_num(session_avg)
        session_range_ref_max=Utils.fmt_num(session_range_ref_max)

        #print(session_range_ref_max)

        session_range_ref_last=session_range_ref-s_range

        # if session_range_ref_last<=0:
        #     session_range_ref=session_range_ref_max
        #     session_range_ref_last=session_range_ref-s_range



        



        #,F:{s_efficiency},均价:{session_avg}
        session_range_last=max(0,session_range_ref_last)

        s_session=f"{s_session_cn},H:{s_high},L:{s_low},O:{s_open},C:{s_close},波幅:{s_range},均值:{session_range_ref_avg},参考:{session_range_ref},昨日:{session_range_ref_prev},状态:{s_direction_label},V:{s_vol_code},D:{s_direction},剩余:{session_range_last}"

        if session_range_last<=0:
            s_session=Utils.color_text(s_session,"red")


        return {"session_range_ref_max":session_range_ref_max,"session_range_ref":session_range_ref,"session_open":s_open,'session_avg':session_avg,'session_high':s_high,'session_low':s_low,'session_range':s_range,'session_range_ref_prev':session_range_ref_prev,'session_range_ref_avg':session_range_ref_avg},s_session


    def classify_volatility(self,value, q):

        if value <= q["P25"]:
            return "V1"  # 波动压缩（Compression）

        elif value <= q["P50"]:
            return "V2"  # 低波动（Quiet）

        elif value <= q["P75"]:
            return "V3"  # 正常波动（Normal）

        elif value <= q["P95"]:
            return "V4"  # 波动扩张（Expansion）

        return "V5"      # 波动耗尽（Exhaustion）



    def analyze(self,
        df: pd.DataFrame,
        col: str,
        short_window: int = 5,
        long_window: int = 60,
    ) -> dict:

        data = df[col].dropna().astype(float)

        if len(data) < long_window:
            raise ValueError(
                f"{col} 至少需要 {long_window} 条历史数据"
            )

        # -------------------------
        # 仅使用历史数据
        # 预测下一交易日
        # -------------------------

        history = data.iloc[-long_window:]

        recent = history.iloc[-short_window:]

        # -------------------------
        # 使用中位数
        # 更抗异常值
        # -------------------------

        recent_median = float(np.median(recent))
        long_median = float(np.median(history))

        volatility_factor = recent_median / long_median

        # -------------------------
        # Regime Mapping
        # -------------------------

        if volatility_factor < 0.80:

            regime = "LOW_VOL"
            quantile = 0.50
            quantile_label = "P50"

        elif volatility_factor < 1.10:

            regime = "NORMAL_VOL"
            quantile = 0.65
            quantile_label = "P65"

        elif volatility_factor < 1.40:

            regime = "HIGH_VOL"
            quantile = 0.80
            quantile_label = "P80"

        else:

            regime = "EXTREME_VOL"
            quantile = 0.90
            quantile_label = "P90"

        return {
            "regime": regime,
            "quantile": quantile,
            "quantile_label": quantile_label,
            "volatility_factor": round(volatility_factor, 3),
            "recent_median": round(recent_median, 2),
            "long_median": round(long_median, 2),
            "short_window": short_window,
            "long_window": long_window,
        }

    def calc_session_state(self,df):
        
        session_name= df['session'].iloc[-1]
        date= df['date'].iloc[-1]

        df_session = df.groupby(['date', 'session']).agg({
                  'open': 'first',
        'close': 'last',
        'high': 'max',
        'low': 'min'
        }).reset_index()

        df_session['range'] = df_session['high'] - df_session['low']

        df_session['direction'] = df_session['close'] - df_session['open']
        df_session['efficiency'] = (
            abs(df_session['direction']) / df_session['range']
        ).fillna(0)

        df_session['direction_label'] = df_session['direction'].apply(
        lambda x: 'UP' if x > 0 else ('DOWN' if x < 0 else 'FLAT'))

        df_pivot_frame = df_session.pivot(index='date', columns='session')

        df_pivot_frame.columns = [
            f"{col[1]}_{col[0]}" for col in df_pivot_frame.columns
        ]

        df_pivot_frame['total_range'] = df_pivot_frame[['Asia_range','Europe_range','US_range']].sum(axis=1, skipna=True)


        temp_pivot_frame=pd.DataFrame()
        temp_pivot_frame["close"]=df_pivot_frame["Asia_range"]
        temp_quantiles=Quantile.compute_summary(temp_pivot_frame)
        df_pivot_frame["Asia_vol_code"] = df_pivot_frame["Asia_range"].apply(lambda x: self.classify_volatility(x,temp_quantiles))

        temp_pivot_frame=pd.DataFrame()
        temp_pivot_frame["close"]=df_pivot_frame["Europe_range"]
        temp_quantiles=Quantile.compute_summary(temp_pivot_frame)
        df_pivot_frame["Europe_vol_code"] = df_pivot_frame["Europe_range"].apply(lambda x: self.classify_volatility(x,temp_quantiles))


        temp_pivot_frame=pd.DataFrame()
        temp_pivot_frame["close"]=df_pivot_frame["US_range"]
        temp_quantiles=Quantile.compute_summary(temp_pivot_frame)
        df_pivot_frame["US_vol_code"] = df_pivot_frame["US_range"].apply(lambda x: self.classify_volatility(x,temp_quantiles))

        consumption=df_pivot_frame[['Asia_range','Europe_range']].sum(axis=1, skipna=True)
        df_pivot_frame["consumption"] =consumption/df_pivot_frame["total_range"].mean()



        df_pivot_frame["consumption_label"] =df_pivot_frame["consumption"].apply(lambda x: Utils.get_consumption_info(x)['code'])


        
        # df_pivot_frame["SWEEP_TYPE"] = df_pivot_frame.apply(self.calc_sweep_type,axis=1)

        # state_cols = [
        #         "Asia_direction_label",
        #         "Europe_direction_label",
        #         "Asia_vol_code",
        #         "Europe_vol_code",
        #         "consumption_label"
        #     ]

        # #print(df_pivot_frame.columns.tolist())

        # df_pivot_frame["State"] = (
        #     df_pivot_frame[state_cols]
        #     .astype(str)
        #     .agg("_".join, axis=1)
        #     )

        # matrix=pd.crosstab(
        #     df_pivot_frame["State"],
        #     df_pivot_frame["SWEEP_TYPE"],
        #     normalize="index"
        # )

        # print(matrix)
    



        filtered_session = df[(df["session"] == session_name)]
        session_h1_range=filtered_session["range"].quantile(0.95)
        session_h1_range_max=filtered_session["range"].quantile(1)

        #print(session_h1_range_max)
        session_h1_range_max=Utils.fmt_num(session_h1_range_max)




        return {
           "session_h1_range_max":session_h1_range_max,
            "session_frame":df_pivot_frame,
            "session_h1_range":session_h1_range,
            "session":session_name,
        }

    def calc_sweep_type(self,row):

        high_break = row["US_high"] > row["Asia_high"]
        low_break = row["US_low"] < row["Asia_low"]

        if high_break and low_break:
            return "BOTH"

        if high_break:
            return "HIGH"

        if low_break:
            return "LOW"

        return "NONE"

    def get_volatility_info(self,code: str) -> dict:

        mapping = {
            "V1": {
                "name": "Compression",
                "desc": Utils.color_text("波动压缩","yellow"),
                "percentile": "<=P25"
            },
            "V2": {
                "name": "Quiet",
                "desc": Utils.color_text("低波动","green"),
                "percentile": "P25~P50"
            },
            "V3": {
                "name": "Normal",
                "desc": Utils.color_text("正常波动","cyan"),
                "percentile": "P50~P75"
            },
            "V4": {
                "name": "Expansion",
                "desc": Utils.color_text("波动扩张","red"),
                "percentile": "P75~P95"
            },
            "V5": {
                "name": "Exhaustion",
                "desc": Utils.color_text("波动耗尽","magenta"),
                "percentile": ">P95"
            }
        }

        return mapping.get(code, {})

    def build_blocks(self, df,min_hours=1, max_hours=3):

        blocks = []

        df = df.sort_values("datetime").reset_index(drop=True)
        df["hour"] = df["datetime"].dt.hour

        i = 0

        while i < len(df) - 1:

            start = i
            direction = None

            high = df.loc[i, "high"]
            low = df.loc[i, "low"]

            j = i + 1

            while j < len(df):

                curr = df.loc[j]
                prev = df.loc[j - 1]

                # 确定方向
                if direction is None:
                    direction = (
                        "up"
                        if curr["close"] >= df.loc[start, "open"]
                        else "down"
                    )

                # 更新区间高低点
                high = max(high, curr["high"])
                low = min(low, curr["low"])

                hours = j - start + 1

                # 前一根实体范围
                eff_low = min(prev["open"], prev["close"])
                eff_high = max(prev["open"], prev["close"])

                # 反向破坏
                if direction == "up" and curr["close"] < eff_low:
                    break

                if direction == "down" and curr["close"] > eff_high:
                    break

                # 达到最大小时数
                if hours >= max_hours:
                    break

                j += 1

            block_hours = j - start + 1

            if block_hours >= min_hours:

                sub = df.iloc[start:j + 1]

                extension = high - low

                block = {
                    "direction": direction,

                    "session": Utils.get_session(sub.iloc[-1]["hour"]),
                    "date": sub.iloc[-1]["date"],

                    # block 开收盘
                    "open": float(sub.iloc[0]["open"]),
                    "close": float(sub.iloc[-1]["close"]),

                    # block 高低点
                    "high": float(high),
                    "low": float(low),

                    # block 范围
                    "extension": round(extension, 2),

                    # block 时长
                    "hours": block_hours,
                }

                blocks.append(block)

            i = j

        return blocks