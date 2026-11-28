from datetime import datetime
from zoneinfo import ZoneInfo
import os
import re
ANSI_ESCAPE = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
class Utils:
    @staticmethod    
    def fmt_num(num,digits=0):
        str_num = str(num)
        if '.' in str_num:
            return float(str_num[:str_num.index('.') + 1 + digits])
        return float(str_num)

    @staticmethod      
    def clear_screen():
        os.system('cls' if os.name == 'nt' else 'clear')

    @staticmethod
    def diff_le_10(a,b,diff=10):
        return abs(a-b)<=diff

    @staticmethod
    def get_session(hour):
        if 0 <= hour < 8:
            return "Asia"
        elif 8 <= hour < 16:
            return "Europe"
        else:
            return "US"

    @staticmethod   
    def get_weekday_cn(date):
        """
        输入格式：'YYYY-MM-DD'
        返回：星期几（中文）
        """
        weekdays = ["一", "二", "三", "四", "五", "六", "周日"]
        
      
        return weekdays[date.weekday()]
    @staticmethod   
    def get_market_times():
    
        times = {
            "ny": datetime.now(ZoneInfo("America/New_York")),
            "ld": datetime.now(ZoneInfo("Europe/London")),
            "bj": datetime.now(ZoneInfo("Asia/Shanghai"))
        }
        
        formatted_times = {k: v.strftime("%Y-%m-%d %H:%M") for k, v in times.items()}
        
        return formatted_times
    @staticmethod      
    def color_text(text, color):
        """
        color 可选：red, green, yellow,cyan, 
        """
        colors = {
            "red": "\033[91m",
            "green": "\033[92m",
            "yellow": "\033[93m",
            "blue": "\033[94m",
            "cyan": "\033[96m",
            "magenta": "\033[95m",
            "white": "\033[97m",
            "reset": "\033[0m"
        }
        text = ANSI_ESCAPE.sub("", str(text))
        return f"{colors.get(color, '')}{text}{colors['reset']}"
    

    @staticmethod
    def is_within_range_ex(a, b, threshold=5):
        diff = abs(a - b)

        #print(f"Comparing {a} and {b}, difference: {Utils.fmt_num(diff)}, threshold: {threshold}")

        return diff <= threshold

    
    @staticmethod
    def is_within_range(a, b, threshold=10):

        diff = abs(a - b)
        touch = diff <= threshold

       
        if touch:
            return Utils.color_text(b,"green")
        else:
            return b


    @staticmethod
    def get_consumption_info(ratio: float) -> dict:
        """
        日波动消耗率分类

        ratio =
            (Asia_Range + Europe_Range) / ADR

        返回:
        {
            "code": "C1~C4",
            "desc": "状态说明",
            "range": "区间"
        }
        """

        levels = [
            {
                "max": 0.50,
                "code": "C1",
                "desc": "低消耗",
                "range": "<50%"
            },
            {
                "max": 0.80,
                "code": "C2",
                "desc": "正常消耗",
                "range": "50%-80%"
            },
            {
                "max": 1.00,
                "code": "C3",
                "desc": "高消耗",
                "range": "80%-100%"
            },
            {
                "max": float("inf"),
                "code": "C4",
                "desc": "超额消耗",
                "range": ">100%"
            }
        ]

        for level in levels:
            if ratio < level["max"]:
                return {
                    "code": level["code"],
                    "desc": level["desc"],
                    "range": level["range"]
                }

        return {
            "code": "UNKNOWN",
            "desc": "未知状态",
            "range": "-"
        }

    @staticmethod
    def get_wvcr_info(ratio: float) -> dict:
        """
        周波动消耗率(WVCR)分类

        参数:
            ratio:
                当前周波动 / 历史平均周波动

        返回:
            {
                "code": "B1~B4",
                "desc": "中文名称",
                "range": "区间",
                "meaning": "说明"
            }
        """

        states = [
            {
                "max": 0.40,
                "code": "B1",
                "desc": "周初建立阶段",
                "range": "<40%",
                "meaning": "周波动刚开始释放，市场仍有大量剩余空间"
            },
            {
                "max": 0.70,
                "code": "B2",
                "desc": "周内累积阶段",
                "range": "40%-70%",
                "meaning": "周波动正常释放中"
            },
            {
                "max": 0.90,
                "code": "B3",
                "desc": "周内成熟阶段",
                "range": "70%-90%",
                "meaning": "周波动接近历史平均水平"
            },
            {
                "max": float("inf"),
                "code": "B4",
                "desc": "周波动耗尽阶段",
                "range": ">90%",
                "meaning": "周波动已进入高消耗区域"
            }
        ]

        for state in states:
            if ratio < state["max"]:
                return {
                    "code": state["code"],
                    "desc": state["desc"],
                    "range": state["range"],
                    "meaning": state["meaning"]
                }

        return {}

