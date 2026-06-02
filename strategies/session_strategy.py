from wcwidth import wcswidth
from core.utils.comm import Utils
from core.statistics.quantile import Quantile
from data.preprocess.session_builder import SessionBuilder


MAX_DAILY_OFFSET_LIMIT = 30
MAX_WEEKLY_OFFSET_LIMIT = 80
MAX_BARS = 60
MAX_PULLBACK_W=100
MAX_PULLBACK_D=50
MAX_SESSION_OFFSET=10
MAX_HV_W=200
MAX_HV_LIMIT=150
FIB_GODENG_RATIO=0.382

class SessionStrategy:
    def __init__(self):
        pass

    def run(self, df_h1,df_d1,df_w1,pos):
        self.df_h1 = df_h1
        self.df_d1 = df_d1
        self.df_w1 = df_w1
        self.positions=pos
        self.output()

    def output(self):

        local_time=Utils.get_market_times()

        bj=local_time.get("bj")
        ny=local_time.get("ny")
        ld=local_time.get("ld")
        header = f"XAU/USD Real-Time Monitoring Dashboard [北京:{bj},纽约:{ny},伦敦:{ld}]"
        print("=" * wcswidth(header))
        print(header)
        print("=" * wcswidth(header))


        sb = SessionBuilder()
        blocks = sb.build_blocks(self.df_h1)
        session_state=sb.calc_current_session_state(self.df_h1)

        session_name=session_state["session"]
        session_frame=session_state["session_frame"]

        session_data,session_desc=sb.build_session(session_name,session_frame)


        self.display_line("时区信息",session_desc)

        if session_name=="Europe":
            _,asia_session=sb.build_session("Asia",session_frame)
            self.display_line("",asia_session)

        if session_name=="US":
            _,asia_session=sb.build_session('Asia',session_frame)
            _,europe_session=sb.build_session('Europe',session_frame)
            self.display_line("",asia_session)
            self.display_line("",europe_session)


            
        s_range_filed=f"{session_name}_range"

        session_prev=session_frame.iloc[-2]
        session_last=session_frame.iloc[-1]

        ref_range_session_prev=session_prev["total_range"]

     
        ref_range_session_completion=session_last["total_range"]
        ref_range_session_avg=session_frame["total_range"].mean()
        ref_range_session_total=session_frame["total_range"].quantile(0.7)

        ref_range_session_completion=Utils.fmt_num(ref_range_session_completion)
        ref_range_session_total=Utils.fmt_num(ref_range_session_total) 
        ref_range_session_avg=Utils.fmt_num(ref_range_session_avg) 
        ref_range_session_prev=Utils.fmt_num(ref_range_session_prev)

        ref_range_session_val=ref_range_session_total+ref_range_session_prev+ref_range_session_avg
        ref_range_session_val=ref_range_session_val/3
        ref_range_session_val=Utils.fmt_num(ref_range_session_val)


        session_completion=f"全时:{ref_range_session_completion},均值:{ref_range_session_avg},参考:{ref_range_session_val},昨日:{ref_range_session_prev},分位点:P70,剩余:{max(0,ref_range_session_val-ref_range_session_completion)}"
        self.display_line("",session_completion)



        block1=blocks[-2]
        block2=blocks[-1]

        block1_l=block1['low']
        block1_h=block1['high']
        block1_o=block1['open']
        block1_c=block1['close']


        block1_r=block1['extension']
        block1_d=block1['direction']

        block1_o=Utils.fmt_num(block1_o)
        block1_c=Utils.fmt_num(block1_c)
        
        block1_l=Utils.fmt_num(block1_l)
        block1_h=Utils.fmt_num(block1_h)
        block1_r=Utils.fmt_num(block1_r)
        block1_t=block1['hours']


        block2_l=block2['low']
        block2_h=block2['high']

        block2_o=block2['open']
        block2_c=block2['close']


        block2_r=block2['extension']
        block2_d=block2['direction']

        block2_o=Utils.fmt_num(block2_o)
        block2_c=Utils.fmt_num(block2_c)

        block2_l=Utils.fmt_num(block2_l)
        block2_h=Utils.fmt_num(block2_h)
        block2_r=Utils.fmt_num(block2_r)
        block2_t=block2['hours']
        print("\n")

        
 
        block1_dir=Utils.color_text("涨","green") if block1_d.upper()=="UP" else Utils.color_text("跌","red")
        block2_dir=Utils.color_text("涨","green") if block2_d.upper()=="UP" else Utils.color_text("跌","red")

        

        self.display_line("波段信息",f"Block#1,L:{block1_l},H:{block1_h},O:{block1_o},C:{block1_c},R:{block1_r},T:{block1_t},D:{block1_dir}")
        self.display_line("       ",f"Block#2,L:{block2_l},H:{block2_h},O:{block2_o},C:{block2_c},R:{block2_r},T:{block2_t},D:{block2_dir}")


        cur_low=max(block1_l,block2_l)
        cur_high=min(block1_h,block2_h)
        session_h1_range=session_state["session_h1_range"]
        session_h1_range=Utils.fmt_num(session_h1_range)

        session_range=session_data["session_range"]

        next_upper_bound=cur_low+session_h1_range
        next_lower_bound=cur_high-session_h1_range

        next_upper_bound=Utils.fmt_num(next_upper_bound)
        next_lower_bound=Utils.fmt_num(next_lower_bound)

        print("\n")

        wave_alert=f"波段:{next_lower_bound} - {next_upper_bound},理由:波段循环交替,波幅:{next_upper_bound-next_lower_bound},参考:{session_h1_range}"

        last_close=self.df_h1['close'].iloc[-1]

        if Utils.is_within_range_ex(last_close,next_lower_bound):
            wave_alert=Utils.color_text(wave_alert,"green")

        if Utils.is_within_range_ex(last_close,next_upper_bound):
            wave_alert=Utils.color_text(wave_alert,"red")

        self.display_line("决策参考",wave_alert)
      

        

       
        session_high=session_data["session_high"]
        session_low=session_data["session_low"]

        session_range_ref_p60=session_data["session_range_ref_p60"]
        session_range_ref_p80=session_data["session_range_ref_p80"]
        session_range_ref_avg=session_data["session_range_ref_avg"]



        mid_p50_d1=self.df_d1["mid"].quantile(0.5)
        MAX_DAILY_OFFSET_LIMIT=Utils.fmt_num(mid_p50_d1)


        price_mid_d1 = self.df_d1['mid'].iloc[-1]
        price_avg_d1 = self.df_d1['avg'].iloc[-1]
        price_avg_d2 = self.df_d1['avg'].iloc[-2]
        price_avg_d3 = self.df_d1['avg'].iloc[-3]
        price_avg_d4 = self.df_d1['avg'].iloc[-4]
        price_avg_d5 = self.df_d1['avg'].iloc[-5]

        price_avg_d1=Utils.fmt_num(price_avg_d1)
        price_avg_d2=Utils.fmt_num(price_avg_d2)
        price_avg_d3=Utils.fmt_num(price_avg_d3) 
        price_avg_d4=Utils.fmt_num(price_avg_d4) 
        price_avg_d5=Utils.fmt_num(price_avg_d5) 



        d_space_p=MAX_DAILY_OFFSET_LIMIT*FIB_GODENG_RATIO
        d_space_p=Utils.fmt_num(d_space_p)
        d_space_a=price_avg_d1-d_space_p
        d_space_b=price_avg_d1+d_space_p
        d_space_a=Utils.fmt_num(d_space_a)
        

        alert_d1=f"日线:{d_space_a} - {price_avg_d1},理由:日线均值回归,{price_avg_d1} - {d_space_b},浮动:{d_space_p}"

        if d_space_a<last_close<price_avg_d1:
            alert_d1=Utils.color_text(alert_d1,"green")
     
        if price_avg_d1<last_close<d_space_b:
            alert_d1=Utils.color_text(alert_d1,"red")


        self.display_line("",alert_d1)

        pressure_time_alart="压力时间:23:30 - 24:00"
        TRADE_ACTION="时区/偏离/回归/中继突破"
        TRADE_ACTION=Utils.color_text(TRADE_ACTION,"green")

        if session_range>=session_range_ref_avg:   
            TRADE_ACTION="波段/偏离/回归/中继突破"
            TRADE_ACTION=Utils.color_text(TRADE_ACTION,"yellow")
            
        self.display_line("",f"模式:{TRADE_ACTION},{pressure_time_alart}")

        print("\n")


        p1=price_avg_d1-MAX_DAILY_OFFSET_LIMIT
        p2=price_avg_d1+MAX_DAILY_OFFSET_LIMIT
        p3=last_close-p1
        p3=Utils.fmt_num(p3)
        p3=max(p3,0)

        p4=p2-last_close
        p4=Utils.fmt_num(p4)
        p4=max(p4,0)

        target_price=f"{p1},{p2} - {p3},{p4}"

        session_est_low=session_high-session_range_ref_p80
        session_est_high=session_low+session_range_ref_p80

        session_point_low=last_close-session_est_low
        session_point_high=session_est_high-last_close

        session_point_low=Utils.fmt_num(session_point_low)
        session_point_high=Utils.fmt_num(session_point_high)


        daily_offset=abs(last_close-price_avg_d1)
        daily_offset=Utils.fmt_num(daily_offset)

        alert_session=f"{session_est_low},{session_est_high} - {session_point_low},{session_point_high},预期波幅:{session_range_ref_p80},剩余:{max(0,session_range_ref_p80-session_range)}"

        self.display_line("目标价位",f"时区:{alert_session}")
        self.display_line("",f"日线:{target_price},预期偏离:{MAX_DAILY_OFFSET_LIMIT},剩余:{max(0,MAX_DAILY_OFFSET_LIMIT-daily_offset)}")

        estimate_d1=Quantile.estimate_range(self.df_d1, last_close)
        estimate_w1=Quantile.estimate_range(self.df_w1, last_close)

        est_w1_remaining_point=estimate_w1["price_ranges"][0]["remaining_points"]
        est_w1_remaining_q_val=estimate_w1["price_ranges"][0]["q_val"]

        w1_exp_low,w1_exp_high =estimate_w1["price_ranges"][0]["fixed"]

        w1_point_low =estimate_w1["price_ranges"][0]["profit_short"]
        w1_point_high =estimate_w1["price_ranges"][0]["profit_long"]

        est_w1_remaining_point=Utils.fmt_num(est_w1_remaining_point)

        w1_target_price=f"{w1_exp_low},{w1_exp_high} - {w1_point_low},{w1_point_high}"
        self.display_line("",f"周线:{w1_target_price},预期波幅:{est_w1_remaining_q_val},剩余:{est_w1_remaining_point}")
        
        print("\n")

        daily_offset=abs(last_close-price_avg_d1)
        daily_offset=Utils.fmt_num(daily_offset)


        daily_offset_text=f"日线偏离:{daily_offset}"
        if daily_offset>=MAX_DAILY_OFFSET_LIMIT/2:
            daily_offset_text=Utils.color_text(daily_offset_text,"red")


        price_avg_w1 = self.df_w1['avg'].iloc[-1]
        price_avg_w2 = self.df_w1['avg'].iloc[-2]
        price_avg_w3 = self.df_w1['avg'].iloc[-3]
        
        price_avg_w1=Utils.fmt_num(price_avg_w1)
        price_avg_w2=Utils.fmt_num(price_avg_w2)
        price_avg_w3=Utils.fmt_num(price_avg_w3) 

        weekly_offset=abs(last_close-price_avg_w1)
        weekly_offset=Utils.fmt_num(weekly_offset)
        
        mid_p50_w1=self.df_w1["mid"].quantile(0.5)
        MAX_WEEKLY_OFFSET_LIMIT=Utils.fmt_num(mid_p50_w1)


        
        weekly_offset_text=f"周线偏离:{weekly_offset}"

        if weekly_offset>=MAX_WEEKLY_OFFSET_LIMIT:
            weekly_offset_text=Utils.color_text(weekly_offset_text,"yellow")
  

        d1_h=self.df_d1['high'].iloc[-1]
        d1_l=self.df_d1['low'].iloc[-1]
        d1_r=self.df_d1['range'].iloc[-1]

        
        d1_h=Utils.fmt_num(d1_h)
        d1_l=Utils.fmt_num(d1_l)
        d1_r=Utils.fmt_num(d1_r) 


        w1_h=self.df_w1['high'].iloc[-1]
        w1_l=self.df_w1['low'].iloc[-1]
        w1_r=self.df_w1['range'].iloc[-1]

        
        w1_h=Utils.fmt_num(w1_h)
        w1_l=Utils.fmt_num(w1_l)
        w1_r=Utils.fmt_num(w1_r) 


        self.display_line("最新价格",f"{last_close}",note=f"{daily_offset_text},{weekly_offset_text}")
        self.display_line("日线均值", f"{Utils.is_within_range(last_close,price_avg_d1)},{Utils.is_within_range(last_close,price_avg_d2)},{Utils.is_within_range(last_close,price_avg_d3)}",note=f"日线波幅:{d1_r},最低:{d1_l},最高:{d1_h}")
        self.display_line("周线均值", f"{Utils.is_within_range(last_close,price_avg_w1)},{Utils.is_within_range(last_close,price_avg_w2)},{Utils.is_within_range(last_close,price_avg_w3)}",note=f"周线波幅:{w1_r},最低:{w1_l},最高:{w1_h}")





        dv=self.df_d1['range'].quantile(0.5)
        wv=self.df_w1['range'].quantile(0.5)
 

        dv=Utils.fmt_num(dv)
        wv=Utils.fmt_num(wv)


        hv_d1=self.df_d1['range'].iloc[-1]
        hv_d2=self.df_d1['range'].iloc[-2]
        hv_d3=self.df_d1['range'].iloc[-3]
        hv_d4=self.df_d1['range'].iloc[-4]
        hv_d5=self.df_d1['range'].iloc[-5]
        hv_d1=Utils.fmt_num(hv_d1)
        hv_d2=Utils.fmt_num(hv_d2)
        hv_d3=Utils.fmt_num(hv_d3) 
        hv_d4=Utils.fmt_num(hv_d4) 
        hv_d5=Utils.fmt_num(hv_d5) 

        hv_w1=self.df_w1['range'].iloc[-1]
        hv_w2=self.df_w1['range'].iloc[-2]
        hv_w3=self.df_w1['range'].iloc[-3]
        hv_w4=self.df_w1['range'].iloc[-4]
        hv_w5=self.df_w1['range'].iloc[-5]

        hv_w1=Utils.fmt_num(hv_w1)
        hv_w2=Utils.fmt_num(hv_w2)
        hv_w3=Utils.fmt_num(hv_w3) 
        hv_w4=Utils.fmt_num(hv_w4) 
        hv_w5=Utils.fmt_num(hv_w5) 

        
        self.display_line("历史波动", f"{hv_d1},{hv_d2},{hv_d3},{hv_d4},{hv_d5} - {hv_w1},{hv_w2},{hv_w3},{hv_w4},{hv_w5}",note=f"{dv} - {wv}")
       
        print("\n")

        
        for item in estimate_d1["price_ranges"]:

            fixed_low, fixed_high =item["fixed"]
            fixed_low=Utils.fmt_num(fixed_low)
            fixed_high=Utils.fmt_num(fixed_high)


            profit_long=item["profit_long"]
            profit_short=item["profit_short"]
            


            level=item["level"]
            q_val =item["q_val"]
            remaining_points=item["remaining_points"]
            q_val=Utils.fmt_num(q_val)
            remaining_points=Utils.fmt_num(remaining_points)

            desc=f"低位:{fixed_low},高位:{fixed_high},分位点:{level},极值:{q_val},剩余:{remaining_points}"
            if remaining_points<=0:
                desc=self.color_text(desc,"red")

                

            self.display_line("日线置信" if item["level"] == "P50" else "", f'{profit_short},{profit_long}',note=desc)

        print("\n")
        
        for item in estimate_w1["price_ranges"]:

            fixed_low, fixed_high =item["fixed"]
            fixed_low=Utils.fmt_num(fixed_low)
            fixed_high=Utils.fmt_num(fixed_high)


            profit_long=item["profit_long"]
            profit_short=item["profit_short"]
            


            level=item["level"]
            q_val =item["q_val"]
            remaining_points=item["remaining_points"]
            q_val=Utils.fmt_num(q_val)
            remaining_points=Utils.fmt_num(remaining_points)

            desc=f"低位:{fixed_low},高位:{fixed_high},分位点:{level},极值:{q_val},剩余:{remaining_points}"
            if remaining_points<=0:
                desc=self.color_text(desc,"red")

            self.display_line("周线置信" if item["level"] == "P50" else "", f'{profit_short},{profit_long}',note=desc)
        
        #当前持仓
        print("\n")
        position=self.positions
        buy_volume=position["buy_volume"]
        sell_volume=position["sell_volume"]
        net_volume=position["net_volume"]
        # profit_rate=position["profit_rate"]
        # lost_price=position["lost_price"]
        pos_text=f"多单:{Utils.fmt_num(buy_volume,2)},空单:{Utils.fmt_num(sell_volume,2)},净手数:{Utils.fmt_num(net_volume,2)}"#,浮盈比例:{profit_rate}%,止损价格:{lost_price}
        self.display_line("当前持仓",pos_text)

        print("\n")
        core_pos_alert=Utils.color_text("可配合锁仓保护核心仓位,宏观数据发布及节假日需预先规划空间波动,参考日线二档价位","green")
        time_desc=Utils.color_text(f'周线首次突破:{MAX_HV_LIMIT},周线收盘小于:{MAX_HV_W}(波动率挤压),警惕下周波动率X2',"yellow")
        self.display_line("入场提示", f"{time_desc},{core_pos_alert}")

        
        self.display_line("风险日志", f"美国节假日需注意机构恶意操作,切断网络,禁止下单,记录时间:2025/11/28 下午13:20,感恩节")



    def display_line(self, label, value, width=25, note=None):
        """
        显示一行数据（CJK 安全，对齐稳定）

        参数:
            label (str): 数据标签
            value (Any): 数据值
            width (int): 标签显示宽度（按视觉宽度）
            note (str, optional): 备注说明
        """
        label = str(label)
        value = str(value)

        # 标签宽度超限时，安全截断并加 ...
        if wcswidth(label) > width:
            label = self.safe_truncate(label, width - 3) + "..."

        label = self.pad_text(label, width)

        line = f"{label} : {value}"

        if note:
            line += f" ({note})"
            
        print(line)

    def safe_truncate(self,text: str, max_width: int) -> str:
        """
        按显示宽度安全截断字符串（不截断半个汉字）
        """
        result = ""
        cur_width = 0

        for ch in text:
            ch_width = wcswidth(ch)
            if cur_width + ch_width > max_width:
                break
            result += ch
            cur_width += ch_width

        return result
    def pad_text(self,text: str, width: int) -> str:
        """
        按显示宽度右填充空格
        """
        text_width = wcswidth(text)
        padding = max(width - text_width, 0)
        return text + " " * padding




        



 