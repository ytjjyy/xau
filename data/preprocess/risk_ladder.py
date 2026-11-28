import os
import sys
import shutil
from core.utils.comm import Utils

color = {
    "EXTREME_DISCOUNT": "green",
    "DISCOUNT": "cyan",
    "FAIR_VALUE": "yellow",
    "PREMIUM": "magenta",
    "EXTREME_PREMIUM": "red"
}

class RiskLadder:

    ZONE_MAP = {
        "EXTREME_DISCOUNT": "ED",
        "DISCOUNT": "D",
        "FAIR_VALUE": "FV",
        "PREMIUM": "P",
        "EXTREME_PREMIUM": "EP"
    }

    def __init__(
            self,
            lower_price: float,
            upper_price: float,
            step: float = 1.0,
            width: int = 32,
            right_padding: int = 2,
            top_margin: int = 1,
            bottom_margin: int = 1,
    ):

        if upper_price <= lower_price:
            raise ValueError(
                "upper_price must be greater than lower_price"
            )

        self.lower_price = lower_price
        self.upper_price = upper_price
        self.step = step

        self.width = width
        self.right_padding = right_padding
        self.top_margin = top_margin
        self.bottom_margin = bottom_margin

        self.range_size = (
                upper_price - lower_price
        )

        if self.range_size>=100:
            self.step = 6


        self.ladder = self._generate_ladder()

    # -----------------------------
    # 风险区域
    # -----------------------------
    def _get_zone(self, score):

        if score <= 10:
            return "EXTREME_DISCOUNT"

        elif score <= 25:
            return "DISCOUNT"

        elif score <= 75:
            return "FAIR_VALUE"

        elif score <= 90:
            return "PREMIUM"

        else:
            return "EXTREME_PREMIUM"

    # -----------------------------
    # 生成梯子
    # -----------------------------
    def _generate_ladder(self):

        ladder = []

        price = self.lower_price

        while price <= self.upper_price + 1e-8:

            score = (
                    (price - self.lower_price)
                    / self.range_size
            ) * 100

            ladder.append({
                "price": round(price, 2),
                "score": round(score, 1),
                "zone": self._get_zone(score)
            })

            price += self.step

  
        return ladder

    # -----------------------------
    # 查询价格
    # -----------------------------
    def get_price_info(self, price):

        score = (
                (price - self.lower_price)
                / self.range_size
        ) * 100

        score = max(0, min(100, score))

        return {
            "price": price,
            "score": round(score, 1),
            "zone": self._get_zone(score)
        }

    # -----------------------------
    # 获取终端大小
    # -----------------------------
    def _term_size(self):

        size = shutil.get_terminal_size()

        return size.columns, size.lines

    # -----------------------------
    # 构建显示内容
    # -----------------------------
    def _build_rows(self, current_price,avg):
        rows = []

        closest_price = min(
            self.ladder,
            key=lambda x: abs(
                x["price"] - current_price
            )
        )["price"]

        for item in reversed(self.ladder):

            price = item["price"]
            score = item["score"]
            offset=abs(avg-price)

            #print(avg,price)


            zone = self.ZONE_MAP[item["zone"]]

            # 先拼整行（不加颜色）
            line = (
                f"{price:>8.2f} "
                f"F{int(offset):02d} "
                f"P{int(score):03d} "
                f"{zone:<2}"
            )

            # 如果是当前价格那一档 → 整行染色
            if price == closest_price:
                line = Utils.color_text(
                    line,
                    "white"
                )
            
            line = Utils.color_text(line, color[item["zone"]])
            
            rows.append(line)

        return rows


    # -----------------------------
    # 渲染
    # -----------------------------
    def render(self, current_price,avg):

        term_width, term_height = (
            self._term_size()
        )

        rows = self._build_rows(
            current_price,avg
        )

        


        ladder_height = len(rows)

        start_col = max(
            1,
            term_width
            - self.width
            - self.right_padding
        )

        usable_height = (
                term_height
                - self.top_margin
                - self.bottom_margin
        )

        start_row = max(
            self.top_margin,
            (usable_height - ladder_height) // 2
        )

        for idx, line in enumerate(rows):

            sys.stdout.write(
                f"\033[{start_row + idx};"
                f"{start_col}H"
                f"{line:<{self.width}}"
            )

        sys.stdout.flush()

        return rows
