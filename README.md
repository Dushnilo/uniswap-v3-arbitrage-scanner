Uniswap V3 Arbitrage Scanner

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Web3.py](https://img.shields.io/badge/web3.py-6.0+-orange.svg)](https://github.com/ethereum/web3.py)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

> 🚨 **Educational Purpose Only** - This code is for learning purposes, do not use for real trading!

Real-time arbitrage scanner for Uniswap V3 on Arbitrum network. Detects multi-hop arbitrage opportunities across 100+ liquidity pools.

## ✨ Features
- 🔍 **Real-time monitoring** - WebSocket connection to 100+ Uniswap V3 pools
- 🔄 **Multi-hop routes** - Automatic generation of 3-6 step chains
- ⚡ **Instant verification** - On-chain verification via Multicall contract
- 💾 **Smart caching** - Pool metadata saved locally
- 📊 **Profit calculation** - Real-time PnL with fee accounting
- 🎯 **Targeted analysis** - Recalculates only changed pairs

## 🏗️ Architecture
```
WebSocket Stream → Price Updates → Route Analysis → Profit Check → On-chain Verify
        ↓                ↓              ↓              ↓              ↓
     100+ pools      Real-time      Multi-hop      MIN_PROFIT     Multicall
                     snapshots      routes         threshold      simulation
```

## 🚀 Quick Start

### Requirements
```bash
Python 3.9+
Alchemy API key (free tier is enough)
```

### Installation
```bash
# Clone repository
git clone https://github.com/Dushnilo/uniswap-v3-arbitrage-scanner.git
cd uniswap-v3-arbitrage-scanner

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env - add your Alchemy API key
```

### Configuration
Copy `.env.example` to `.env` and edit:
```bash
ALCHEMY_API_KEY=your_alchemy_key    # Alchemy API key
START_TOKEN=USDC                    # Starting token
MIN_PROFIT=0.1                      # Minimum profit % to trigger
INITIAL_AMOUNT=500                  # Starting amount in USDC
AGGRESSION_FACTOR=1.05              # Position size multiplier
```

### Run
```bash
python main.py
```

**Example output:**
```
📊 Monitoring 6 routes
🔍 Monitoring 5 pairs
✅ Verification connection established
📡 Listening to blockchain events...
💰 PROFIT 0.2432% | USDC --(USDC/WETH)--> WETH --(ARB/WETH)--> ARB --(ARB/USDC)--> USDC
```

## 📊 How It Works
### 1. Route Generation
Generates all possible cyclical paths starting and ending with USDC:
```python
# Example route: USDC → WETH → ARB → USDC
[
    {'ticker': 'USDC/WETH', 't_in': 'USDC'},
    {'ticker': 'ARB/WETH', 't_in': 'WETH'},
    {'ticker': 'ARB/USDC', 't_in': 'ARB'}
]
```

### 2. Price Monitoring
- Listens to `Swap` events via WebSocket
- Maintains real-time price snapshot for each pool
- Triggers analysis only on changed pairs (via queue)

### 3. Profit Calculation
```python
# For each step in route
if step['t_in'] == pool.token0:
    amount *= price * (1 - fee)
else:
    amount *= (1 / price) * (1 - fee)

profit_pct = (final_amount - initial_amount) * 100
```

### 4. On-chain Verification
Uses Multicall to verify opportunity in current block:
```python
# Send all quoter requests in a single RPC call
multicall.aggregate([
    quoter.quoteExactInputSingle(pool1, amount1),
    quoter.quoteExactInputSingle(pool2, amount2),
    quoter.quoteExactInputSingle(pool3, amount3)
])
```

## 📁 Project Structure
```
uniswap-v3-arbitrage-scanner/
├── .env.example           # Environment variables template
├── requirements.txt       # Dependencies
├── main.py                # Entry point
├── config.py              # Configuration (reads .env)
├── pools.py               # Pool addresses database
├── core/
│   ├── engine.py          # WebSocket & price tracking
│   ├── routes.py          # Route generation
│   └── state.py           # Shared state & queue
├── utils/
│   ├── blockchain.py      # Web3 & contract interactions
│   ├── checker.py         # On-chain verification
│   └── metadata_loader.py # Pool metadata caching
└── pools_data.json        # Pool metadata cache
```

## 🎯 Supported DEXes
- ✅ Uniswap V3 (0.01%, 0.05%, 0.3%, 1% fees)
- 🔄 PancakeSwap V3 (planned)
- 🔄 SushiSwap V3 (planned)
- 🔄 Ramses V2 (planned)

## ⚠️ Limitations & Disclaimer
This is an **educational project** with significant limitations:
- **Latency**: 2-5 seconds (not competitive with MEV bots)
- **No execution**: Only detects and verifies, doesn't send transactions
- **Gas not considered**: Profit calculation excludes gas costs
- **Single chain**: Arbitrum only (no cross-chain arbitrage)
- **No slippage**: Assumes infinite liquidity
- **No flashloans**: Uses only own capital

**DO NOT USE WITH REAL MONEY** - You will lose funds due to:
- MEV competition
- Transaction latency
- Gas costs
- Price slippage
- Front-running

## 🛠️ Development
### Adding a New Pool
1. Add to `pools.py`:
```python
ALL_POOLS["TOKEN0/TOKEN1:0.3_UNI-V3"] = "0xpool_address"
```
2. Run the scanner - metadata will be cached automatically

---

> **Built for learning DeFi arbitrage** - Not financial advice. DYOR.

---

Uniswap V3 Arbitrage Scanner

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Web3.py](https://img.shields.io/badge/web3.py-6.0+-orange.svg)](https://github.com/ethereum/web3.py)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

> 🚨 **Внимание: Образовательный проект** - Этот код создан для обучения, не используйте его для реальной торговли!

Real-time сканер арбитражных возможностей для Uniswap V3 в сети Arbitrum. Обнаруживает многошаговые арбитражные пути через 100+ пулов ликвидности.

## ✨ Возможности
- 🔍 **Real-time мониторинг** - WebSocket подключение к 100+ пулам Uniswap V3
- 🔄 **Многошаговые маршруты** - Автоматическая генерация цепочек из 3-6 шагов
- ⚡ **Мгновенная верификация** - Проверка на цепи через Multicall контракт
- 💾 **Умное кеширование** - Метаданные пулов сохраняются локально
- 📊 **Расчет профита** - PnL в реальном времени с учетом комиссий
- 🎯 **Точечный анализ** - Пересчет только изменившихся пар

## 🏗️ Архитектура
```
WebSocket Stream → Price Updates → Route Analysis → Profit Check → On-chain Verify
        ↓                ↓              ↓              ↓              ↓
     100+ pools      Real-time      Multi-hop      MIN_PROFIT     Multicall
                     snapshots      routes         threshold      simulation
```

## 🚀 Быстрый старт

### Требования
```bash
Python 3.9+
API ключ Alchemy (бесплатного тарифа достаточно)
```

### Установка
```bash
# Клонируем репозиторий
git clone https://github.com/Dushnilo/uniswap-v3-arbitrage-scanner.git
cd uniswap-v3-arbitrage-scanner

# Устанавливаем зависимости
pip install -r requirements.txt

# Настраиваем окружение
cp .env.example .env
# Редактируем .env - добавляем ваш API ключ Alchemy
```

### Настройка
Скопируйте `.env.example` в `.env` и отредактируйте:
```python
ALCHEMY_API_KEY=ваш_ключ_alchemy    # API ключ Alchemy
START_TOKEN=USDC                    # Стартовый токен
MIN_PROFIT=0.1                      # Минимальный профит в % для срабатывания
INITIAL_AMOUNT=500                  # Стартовая сумма в USDC
AGGRESSION_FACTOR=1.05              # Множитель позиции
```

### Запуск
```bash
python main.py
```

**Пример вывода:**
```
📊 Мониторинг 6 маршрутов
🔍 Мониторинг 5 пар
✅ Соединение для верификации установлено
📡 Слушаю события блокчейна...
💰 ПРОФИТ 0.2432% | USDC --(USDC/WETH)--> WETH --(ARB/WETH)--> ARB --(ARB/USDC)--> USDC
```

## 📊 Как это работает
### 1. Генерация маршрутов
Генерирует все возможные циклические пути, начинающиеся и заканчивающиеся на USDC:
```python
# Пример маршрута: USDC → WETH → ARB → USDC
[
    {'ticker': 'USDC/WETH', 't_in': 'USDC'},
    {'ticker': 'ARB/WETH', 't_in': 'WETH'},
    {'ticker': 'ARB/USDC', 't_in': 'ARB'}
]
```

### 2. Мониторинг цен
- Слушает события `Swap` через WebSocket
- Поддерживает актуальный снимок цен для каждого пула
- Запускает анализ только по изменившимся парам (через очередь)

### 3. Расчет профита
```python
# Для каждого шага в маршруте
if step['t_in'] == pool.token0:
    amount *= price * (1 - fee)
else:
    amount *= (1 / price) * (1 - fee)

profit_pct = (final_amount - initial_amount) * 100
```

### 4. Верификация на цепи
Использует Multicall для проверки возможности в текущем блоке:
```python
# Отправляем все запросы квотера одним RPC вызовом
multicall.aggregate([
    quoter.quoteExactInputSingle(pool1, amount1),
    quoter.quoteExactInputSingle(pool2, amount2),
    quoter.quoteExactInputSingle(pool3, amount3)
])
```

## 📁 Структура проекта
```
uniswap-v3-arbitrage-scanner/
├── .env.example           # Шаблон переменных окружения
├── requirements.txt       # Зависимости
├── main.py                # Точка входа
├── config.py              # Конфигурация (читает .env)
├── pools.py               # База адресов пулов
├── core/
│   ├── engine.py          # WebSocket и отслеживание цен
│   ├── routes.py          # Генерация маршрутов
│   └── state.py           # Общее состояние и очередь
├── utils/
│   ├── blockchain.py      # Web3 и взаимодействие с контрактами
│   ├── checker.py         # Верификация на цепи
│   └── metadata_loader.py # Кеширование метаданных пулов
└── pools_data.json        # Кеш метаданных пулов
```

## 🎯 Поддерживаемые DEX
- ✅ Uniswap V3 (0.01%, 0.05%, 0.3%, 1% комиссии)
- 🔄 PancakeSwap V3 (в планах)
- 🔄 SushiSwap V3 (в планах)
- 🔄 Ramses V2 (в планах)

## ⚠️ Ограничения и дисклеймер
Это **образовательный проект** со значительными ограничениями:
- **Задержка**: 2-5 секунд (не конкурентно с MEV ботами)
- **Нет исполнения**: Только детектирует и верифицирует, не отправляет транзакции
- **Газ не учитывается**: Расчет профита исключает стоимость газа
- **Одна сеть**: Только Arbitrum (нет кросс-чейн арбитража)
- **Нет проскальзывания**: Предполагает бесконечную ликвидность
- **Нет флеш-займов**: Использует только свой капитал

**НЕ ИСПОЛЬЗУЙТЕ С РЕАЛЬНЫМИ ДЕНЬГАМИ** - Вы потеряете средства из-за:
- MEV конкуренции
- Задержек транзакций
- Стоимости газа
- Проскальзывания цены
- Фронт-раннинга

## 🛠️ Разработка
### Добавление нового пула
1. Добавьте в `pools.py`:
```python
ALL_POOLS["TOKEN0/TOKEN1:0.3_UNI-V3"] = "0xадрес_пула"
```
2. Запустите сканер - метаданные закешируются автоматически

---

> **Создано для изучения DeFi арбитража** - Не финансовый совет. DYOR.
