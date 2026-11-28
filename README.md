# GoldQuant

A session-aware quantitative trading framework for XAU/USD that combines volatility forecasting, market regime detection, and adaptive risk management.

---

## Overview

GoldQuant is a quantitative trading system specifically designed for the gold market (XAU/USD).

The framework models the unique behavior of global trading sessions and estimates how much price movement has already occurred versus how much opportunity may remain.

By combining session statistics, volatility forecasting, and multi-timeframe analysis, the system seeks to identify high-probability trading opportunities while maintaining strict risk control.

---

## Core Concepts

The market does not move randomly throughout the day.

Different trading sessions exhibit repeatable statistical characteristics:

- Asian Session
- London Session
- New York Session

GoldQuant continuously evaluates:

- Current session progress
- Historical session range distribution
- Remaining expected movement
- Volatility regime
- Trend strength
- Mean reversion probability

This allows the strategy to determine whether sufficient statistical edge still exists before entering a position.

---

## Key Features

### Session Intelligence

- Session classification
- Historical session range analysis
- Session completion estimation
- Remaining range prediction
- Intraday opportunity scoring

### Volatility Modeling

- Historical volatility analysis
- Dynamic volatility regime detection
- Expected range forecasting
- Volatility-adjusted risk management

### Market Structure Analysis

- Multi-timeframe trend evaluation
- Momentum detection
- Mean reversion analysis
- Market regime classification

### Risk Management

- Dynamic position sizing
- Volatility-based exposure control
- Session-aware risk allocation
- Drawdown protection

### Execution Infrastructure

- Real-time market data processing
- Automated signal generation
- Historical research support
- Live trading deployment

---

## Architecture

```text
Market Data
     │
     ▼
Session Analyzer
     │
     ▼
Volatility Engine
     │
     ▼
Market Regime Detector
     │
     ▼
Signal Generator
     │
     ▼
Risk Manager
     │
     ▼
Execution Engine
```

## Data Source

Current market data is provided through:

- MetaTrader 5 (MT5)
- TMGM Broker

Supported Data:

- Tick Data
- 1 Minute Bars
- 5 Minute Bars
- 15 Minute Bars
- 1 Hour Bars
- 4 Hour Bars
- Daily Bars

Primary Trading Instrument:

- XAUUSD
---

## Trading Philosophy

GoldQuant focuses on answering a simple question:

> How much opportunity remains in the current trading session?

Instead of predicting every market movement, the system attempts to identify situations where:

- Expected reward remains attractive
- Volatility supports participation
- Historical probabilities are favorable
- Risk can be quantified

Only when these conditions align will the strategy consider taking exposure.

---

## Target Market

Primary Instrument:

- XAU/USD (Gold Spot)

Planned Extensions:

- Silver
- Major Forex Pairs
- Index CFDs
- Futures Markets

---

## Running Live Trading

Start the live trading engine:

```bash
python -m live.run_mt5
```

The system will:

1. Connect to MT5
2. Load market data
3. Analyze session conditions
4. Generate trading signals
5. Manage risk dynamically
6. Execute orders automatically

---

## Technology Stack

### Core

- Python
- Pandas
- NumPy

### Quantitative Research

- PyTorch
- GARCH Models
- Transformer Models
- Statistical Analysis

### Trading Infrastructure

- NautilusTrader
- Interactive Brokers
- MetaTrader 5

### Data Processing

- Multi-Timeframe Aggregation
- Session Analytics
- Historical Market Research

---

## Current Research Areas

- Session volatility forecasting
- Remaining range estimation
- GARCH-based volatility prediction
- Transformer-based trend forecasting
- Adaptive leverage models
- Inventory-aware market making
- Reinforcement learning for position management

---

## Vision

Build a professional-grade quantitative trading framework capable of understanding market structure, adapting to changing volatility conditions, and systematically exploiting statistical opportunities in the global gold market.

## Screenshots
###    XAU/USD Real-Time Monitoring Dashboard
![输入图片说明](show.png)
![输入图片说明](Figure_1.png)
![输入图片说明](Figure_2.png)