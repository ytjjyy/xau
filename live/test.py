import os
os.system("")

from nautilus_trader.live.node import TradingNode
from nautilus_trader.config import LoggingConfig
from nautilus_trader.live.config import TradingNodeConfig

from nautilus_trader.adapters.interactive_brokers.common import IB, IB_VENUE

from nautilus_trader.model.data import BarType

from nautilus_trader.adapters.interactive_brokers.config import (
    InteractiveBrokersDataClientConfig,
    InteractiveBrokersExecClientConfig,
    InteractiveBrokersInstrumentProviderConfig,
)

from nautilus_trader.adapters.interactive_brokers.factories import (
    InteractiveBrokersLiveDataClientFactory,
    InteractiveBrokersLiveExecClientFactory,
)

from strategies.session_strategy import (
    SessionStrategy,
    SessionStrategyConfig,
)


def main():

    # =========================
    # 1. Instrument Provider
    # =========================
    instrument_provider = InteractiveBrokersInstrumentProviderConfig(
        load_ids=frozenset(["XAUUSD"]),
    )

    # =========================
    # 2. Data Client
    # =========================
    data_client = InteractiveBrokersDataClientConfig(
        ibg_host="127.0.0.1",
        ibg_port=4001,   # paper
        ibg_client_id=1,
        instrument_provider=instrument_provider,
    )

    # =========================
    # 3. Exec Client
    # =========================
    exec_client = InteractiveBrokersExecClientConfig(
        ibg_host="127.0.0.1",
        ibg_port=4001,
        ibg_client_id=2,
        instrument_provider=instrument_provider,
        account_id="ytjjyy2025",
    )

    # =========================
    # 4. Node Config
    # =========================
    config = TradingNodeConfig(
        trader_id="XAU-LIV",
        logging=LoggingConfig(log_level="INFO"),

        data_clients={IB: data_client},
        exec_clients={IB: exec_client},
    )

    node = TradingNode(config=config)

    node.add_data_client_factory(
        IB,
        InteractiveBrokersLiveDataClientFactory,
    )

    node.add_exec_client_factory(
        IB,
        InteractiveBrokersLiveExecClientFactory,
    )

    node.build()

    #node.portfolio.set_specific_venue(IB_VENUE)

    bar_type = BarType(
        instrument_id=InstrumentId.from_str("XAUUSD.IB"),
        bar_spec=BarSpecification(
            step=1,
            aggregation=BarAggregation.MINUTE,
        ),
        price_type="last",
    )

    # =========================
    # 6. Strategy
    # =========================
    strategy = SessionStrategy(
        config=SessionStrategyConfig(
            instrument_id="XAUUSD",
            bar_type=bar_type,
        )
    )

    node.trader.add_strategy(strategy)

    # =========================
    # 7. RUN
    # =========================
    print("🚀 STARTING NODE...")
    node.run()


if __name__ == "__main__":
    main()