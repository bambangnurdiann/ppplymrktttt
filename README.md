# Polymarket BTC 5-Minute Window Sniper Bot

Bot Python untuk strategi **sniper** pada market Polymarket event *"BTC up/down by end of 5-minute window"*.

## Arsitektur

- `src/config.py`: loading environment variable, parameter strategi, dan risk settings.
- `src/polymarket_client.py`: auth/signing request, fetch market aktif, orderbook/quote, submit order, cek status.
- `src/price_feed.py`: ambil harga BTC dengan retry + validasi schema response.
- `src/window_engine.py`: hitung window 5-menit UTC, window ID, remaining seconds.
- `src/strategy_sniper.py`: logika F1 + F2 + sinyal `UP` / `DOWN` / `SKIP`.
- `src/execution.py`: gating one-bet-per-window, guard liquidity/slippage, dry-run, logging detail.
- `src/main.py`: loop polling slow/fast, reset state saat window berganti.

## Setup

1. Buat virtualenv dan install dependency:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Copy `.env.example` jadi `.env` lalu isi kredensial:

```bash
cp .env.example .env
```

Kunci env utama:
- `POLYMARKET_API_KEY`
- `POLYMARKET_API_SECRET`
- `POLYMARKET_API_PASSPHRASE`
- `POLYMARKET_PRIVATE_KEY`

Parameter default strategi:
- `BEAT_DISTANCE_USD=25`
- `ENTRY_MIN_SEC=7`
- `ENTRY_MAX_SEC=30`
- `SLOW_POLL_SEC=2.0`
- `FAST_POLL_SEC=0.2`
- `FAST_ZONE_SEC=35`

## Cara Run

```bash
python -m src.main
```

## Penjelasan Strategi Sniper

### Konsep dasar
- **Window**: interval 5 menit berbasis UTC (`00:00`, `00:05`, `00:10`, dst).
- **Beat Price**: harga BTC yang di-lock saat window baru dimulai.
- **UP / DOWN**: arah prediksi terhadap posisi harga vs beat sampai window close.
- **Odds**: harga/quote token dari orderbook yang merepresentasikan probabilitas implisit market.

### Filter eksekusi
1. **F1 Time Check**: hanya evaluasi entry jika `7 <= remaining <= 30` detik.
2. **F2 Beat Distance**:
   - jika `btc > beat + 25` => sinyal `UP`
   - jika `btc < beat - 25` => sinyal `DOWN`
   - selain itu => `SKIP`
3. **One Bet per Window**: maksimal satu order sukses per window.

### Mode Dry-Run
- Jika `DRY_RUN=true`, bot **tidak** mengirim order live.
- Bot tetap jalan full pipeline dan menghasilkan `order_id` simulasi untuk sanity check.

## Testing / Sanity Checks

Jalankan unit test:

```bash
pytest -q
```

Cakupan test dasar:
- perhitungan boundary window + remaining seconds
- evaluasi sinyal `UP`/`DOWN`/`SKIP`

## Disclaimer

Bot trading berisiko tinggi. Profit/loss dipengaruhi volatilitas, latency jaringan, kualitas data harga, dan delay matching engine. Gunakan modal yang siap rugi dan lakukan pengujian bertahap (mulai dari dry-run) sebelum live trading.
