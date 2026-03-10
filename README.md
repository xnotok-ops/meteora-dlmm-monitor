# 🔍 Meteora DLMM Position Monitor

Real-time monitoring bot for Meteora DLMM SOL-USDC liquidity positions on Solana. Built to track LP performance, fee accrual, and position health 24/7.

## Why I Built This

Managing DLMM positions manually is painful — price moves fast, bins shift, and you miss rebalance windows. I needed something that watches my position around the clock and alerts me when action is needed.

After failed attempts with TypeScript (library compatibility issues with Solana web3.js), I rebuilt everything in Python and it's been running stable since.

## What It Does

- **Position Tracking** — Monitors active DLMM bin positions and tracks which bins are in/out of range
- **Fee Monitoring** — Tracks accrued fees in real-time (SOL + USDC)
- **P&L Calculation** — Compares current position value vs. initial deposit (including impermanent loss)
- **Alerts** — Notifies when position goes out of range or hits custom thresholds
- **24/7 Uptime** — Runs continuously on VPS managed via PM2

## Tech Stack

| Component | Tool |
|-----------|------|
| Language | Python 3.x |
| Blockchain | Solana (via solana-py / anchorpy) |
| Process Manager | PM2 |
| Hosting | Contabo VPS (Ubuntu) |
| Protocol | Meteora DLMM |

## Project Structure

    meteora-dlmm-monitor/
    ├── monitor.py          # Main monitoring loop
    ├── config.py           # RPC endpoints, wallet config, thresholds
    ├── dlmm_client.py      # Meteora DLMM on-chain data fetcher
    ├── calculator.py       # P&L and fee calculations
    ├── alerts.py           # Notification logic
    ├── requirements.txt    # Python dependencies
    └── ecosystem.config.js # PM2 configuration


## Quick Start

### Prerequisites
- Python 3.9+
- PM2 (`npm install -g pm2`)
- Solana RPC endpoint (Helius / Triton recommended)

### Installation
```bash
git clone https://github.com/xnotok-ops/meteora-dlmm-monitor.git
cd meteora-dlmm-monitor
pip install -r requirements.txt
```

### Configuration
```bash
cp config.example.py config.py
# Edit config.py with your:
# - RPC endpoint
# - Wallet public key
# - Position address
# - Alert thresholds
```

### Run
```bash
# Direct run
python monitor.py

# Run with PM2 (recommended for 24/7)
pm2 start ecosystem.config.js
pm2 save
pm2 startup
```

## Sample Output

[2024-XX-XX 14:32:01] Position: SOL-USDC DLMM
[2024-XX-XX 14:32:01] Active Bin: 1847 | Current Price: $148.23
[2024-XX-XX 14:32:01] Position Range: $142.50 - $155.80
[2024-XX-XX 14:32:01] Status: ✅ IN RANGE
[2024-XX-XX 14:32:01] Fees Earned: 0.42 SOL + 12.8 USDC
[2024-XX-XX 14:32:01] Unrealized P&L: +2.3%


## Lessons Learned

- TypeScript + Solana web3.js + anchor had dependency hell — Python with solana-py was way more stable
- PM2 is essential for VPS bots — auto-restart on crash, log rotation, easy monitoring
- Free RPC endpoints rate-limit hard — paid RPC (Helius) is worth it for 24/7 monitoring
- Meteora DLMM bins work differently from Uniswap v3 ticks — had to learn the math from scratch

## Roadmap

- [ ] Auto-rebalance when position goes out of range
- [ ] Telegram bot integration for mobile alerts
- [ ] Multi-position support
- [ ] Historical performance dashboard

## Disclaimer

This is a personal monitoring tool, not financial advice. DYOR before providing liquidity on any DeFi protocol. Impermanent loss is real.

---

**Built by [@xnotok](https://x.com/xnotok)**

