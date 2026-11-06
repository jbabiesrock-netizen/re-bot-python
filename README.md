# re-bot-python

Python rebuild of the DeFi multi-bot system.

**Goal**: Clean, modular, safety-first. Start with a solid **dry-run arbitrage scanner** on Polygon, then expand.

This is the spiritual successor to the TypeScript `re-bot-project`. Same vision, better language choice for rapid iteration and readability, and a realistic MVP path.

## Current Status (v0.1 — MVP)

| Component              | Status                          |
|------------------------|---------------------------------|
| Project structure      | Done                            |
| Config & safety flags  | Done                            |
| Logging                | Done                            |
| Network / token config | Polygon focused                 |
| DexService (quotes)    | Basic V2 + V3 quoting           |
| ArbitrageBot           | Dry-run scanner (no execution)  |
| Flash-loan / other bots| Planned                         |
| Smart contracts        | Carry over later if needed      |

**Everything runs in dry-run mode by default.** No real transactions until you explicitly disable it and understand the risks.

## Quick Start (macOS)

```bash
# 1. Clone
git clone https://github.com/jbabiesrock-netizen/re-bot-python.git
cd re-bot-python

# 2. Easiest path — use the helper script
chmod +x run.sh
./run.sh
# First run creates .venv, installs deps, copies .env.example → .env
# Edit .env (set a good POLYGON_RPC_URL), then run again

# --- Or manual steps ---
python3 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e .          # installs the package so `python -m rebot.main` works
cp .env.example .env
# Edit .env
python -m rebot.main
```

You should see logs of the bot scanning common pairs and reporting any theoretical opportunities (or clean "no opportunity" cycles).

**Tip**: Public RPCs (`polygon-rpc.com`) are often rate-limited or flaky. A free Alchemy / Infura / QuickNode key makes a big difference.

## Safety Rules (non-negotiable)

1. **Always start with `DRY_RUN_MODE=true`**
2. Use a **separate wallet** with only money you can afford to lose
3. Start with tiny limits (`MAX_TRADE_SIZE_USD`, `MAX_DAILY_LOSS_USD`)
4. Prefer a reliable paid RPC (Alchemy / Infura / QuickNode)
5. Read the logs. Understand what the bot is doing before any live mode

DeFi bots can lose money quickly through gas, slippage, competition, and bugs. This project prioritizes learning and controlled experimentation.

## Project Layout

```
re-bot-python/
├── .env.example
├── requirements.txt
├── pyproject.toml
├── run.sh
├── README.md
├── src/
│   └── rebot/
│       ├── config/          # networks, tokens, settings
│       ├── services/        # DexService (quotes + arb detection)
│       ├── bots/            # ArbitrageBot, future bots
│       ├── utils/           # logger, helpers
│       └── main.py          # orchestrator entrypoint
└── contracts/             # (future) Solidity if we keep them
```

## Roadmap (realistic)

**Phase 1 — MVP (current)**  
Dry-run arbitrage scanner on Polygon (QuickSwap / Sushi / Uni V3 quotes).

**Phase 2**  
Improve quoting accuracy, add more pairs, better gas estimation, structured opportunity logging, USD value via a simple price feed.

**Phase 3**  
Simple execution path (still with strict limits) or flash-loan contract integration.

**Phase 4+**  
Additional bots (yield, liquidation, etc.) only after the core scanner is solid and well-understood.

## Why Python?

- Faster to read, modify, and debug than the previous TypeScript version
- Excellent ecosystem for async, data, and scripting
- Easier for iterative experimentation while learning

## Disclaimer

This is experimental educational software. You can lose money. The authors are not responsible for any losses. Use at your own risk. Always test thoroughly in dry-run mode.

---

*Rebuilt with determination. Start small, stay safe, keep learning.*
