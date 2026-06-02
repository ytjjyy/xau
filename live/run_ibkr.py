import os
os.system("")

from nautilus_trader.model.data import BarType
from nautilus_trader.live.node import TradingNode
from nautilus_trader.config import LoggingConfig
from nautilus_trader.live.config import TradingNodeConfig

from nautilus_trader.adapters.interactive_brokers.common import IB,IBContract

from nautilus_trader.adapters.interactive_brokers.config import (
    InteractiveBrokersDataClientConfig,
    InteractiveBrokersExecClientConfig,
    InteractiveBrokersInstrumentProviderConfig,
    SymbologyMethod,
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

 

    instrument_provider = InteractiveBrokersInstrumentProviderConfig(
        

        load_contracts=frozenset([
            IBContract(
            secType="CMDTY",
            symbol="XAUUSD",
            exchange="SMART",
            )
        ]),


    )
    # =========================
    # 2. Data Client
    # =========================
    data_client = InteractiveBrokersDataClientConfig(
        ibg_host="127.0.0.1",
        ibg_port=4001,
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
        account_id="123456",
    )

    # =========================
    # 4. Trading Node
    # =========================
    config = TradingNodeConfig(
        trader_id="XAU-LIVE",
        logging=LoggingConfig(log_level="OFF",log_level_file="OFF"),
        data_clients={IB: data_client},
        exec_clients={IB: exec_client},
    )

    node = TradingNode(config=config)

    node.add_data_client_factory(
        IB,
        InteractiveBrokersLiveDataClientFactory
    )

    node.add_exec_client_factory(
        IB,
        InteractiveBrokersLiveExecClientFactory
    )

    node.build()

    

    bar_type = BarType.from_str("XAUUSD.IBCMDTY-1-MINUTE-BID-EXTERNAL")

    strategy = SessionStrategy(
        config=SessionStrategyConfig(
            instrument_id="XAUUSD.IBCMDTY",
            bar_type=bar_type
        )
    )

    node.trader.add_strategy(strategy)


    node.run()


if __name__ == "__main__":
    main()