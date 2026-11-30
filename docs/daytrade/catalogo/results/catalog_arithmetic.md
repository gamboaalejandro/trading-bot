# Aritmética del catálogo (generado por `catalog_arithmetic.py`)

Aritmética sobre costes de referencia, resultados commiteados (`09_cripto/results/b_orb.json`) y cifras
transcritas de `RESUMEN_INVESTIGACION.md` y `research/03_metatrader5.md`. No es un backtest.

## 1. Coste de ida y vuelta y stop mínimo para coste/R ≤ 0.10

| scenario | round_trip_pb | min_stop_pb_for_costR_0.10 |
|---|---|---|
| binance_usdm_maker_maker | 4.0 | 40.0 |
| binance_usdm_mixed_maker_in_taker_out | 9.0 | 90.0 |
| binance_usdm_taker_taker | 14.0 | 140.0 |
| binance_spot_bnb_taker | 19.0 | 190.0 |
| binance_spot_taker | 24.0 | 240.0 |
| cfd_us100_low | 0.35 | 3.5 |
| cfd_us100_high | 0.64 | 6.4 |
| cfd_us100_fomc_day | 1.6 | 16.0 |

Stop implícito del ORB-5 de US100 (pb) = coste pb / coste R: {'cfd_us100_low': 31.8, 'cfd_us100_high': 32.0}

## 2. Coste en R con el stop mediano del ORB de la apertura de NY (cripto)

| setup | median_stop_pb | notional_x_equity_at_0.20pct_risk | notional_x_equity_at_0.25pct_risk | costR_binance_usdm_maker_maker | costR_binance_usdm_mixed_maker_in_taker_out | costR_binance_usdm_taker_taker | costR_binance_spot_taker |
|---|---|---|---|---|---|---|---|
| BTCUSDT|NY|DIR | 46.9 | 0.43 | 0.53 | 0.085 | 0.192 | 0.298 | 0.511 |
| ETHUSDT|NY|DIR | 56.5 | 0.35 | 0.44 | 0.071 | 0.159 | 0.248 | 0.425 |
| SOLUSDT|NY|DIR | 73.3 | 0.27 | 0.34 | 0.055 | 0.123 | 0.191 | 0.327 |
| BTCUSDT|NY|BRK | 65.2 | 0.31 | 0.38 | 0.061 | 0.138 | 0.215 | 0.368 |
| ETHUSDT|NY|BRK | 80.9 | 0.25 | 0.31 | 0.049 | 0.111 | 0.173 | 0.297 |
| SOLUSDT|NY|BRK | 106.4 | 0.19 | 0.23 | 0.038 | 0.085 | 0.132 | 0.225 |

Frecuencia de cada tipo de día (% de las sesiones de NYSE con ORB-DIR; los terciles excluyen el primer año sin historia):

| setup | n_sessions | ctx_any_pct | ctx_none_pct | gap_pct | gap_small_pct | inside_pct | cpi_pct | fomc_pct | no_event_pct | trend_down_pct | trend_up_pct | vol_high_pct | vol_low_pct | vol_mid_pct |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BTCUSDT|NY|DIR | 1509 | 66.6 | 33.0 | 60.0 | 39.5 | 14.6 | 4.7 | 3.2 | 92.1 | 44.3 | 53.7 | 28.0 | 37.8 | 28.0 |
| ETHUSDT|NY|DIR | 1509 | 66.5 | 33.2 | 59.4 | 40.2 | 15.3 | 4.7 | 3.2 | 92.1 | 45.7 | 52.3 | 31.0 | 36.0 | 26.9 |

## 3. Presupuesto anual: edge bruto frente a coste medio (R/año y % de equity)

Coste medio en R = bruto − neto de cada escenario (incluye el funding). 252 operaciones/año.

| setup | trades_per_year | gross_R_per_year | cost_R_per_year_maker | cost_R_per_year_mixed | cost_R_per_year_taker | gross_pct_equity_per_year_at_0.25pct | taker_cost_pct_equity_per_year_at_0.25pct |
|---|---|---|---|---|---|---|---|
| BTCUSDT|NY|DIR | 252 | 75.5 | 28.5 | 64.8 | 101.0 | 18.9 | 25.3 |
| ETHUSDT|NY|DIR | 252 | 89.9 | 24.1 | 54.3 | 84.6 | 22.5 | 21.2 |
| BTCUSDT|NY|BRK | 252 | 58.1 | 17.5 | 39.7 | 62.0 | 14.5 | 15.5 |
| ETHUSDT|NY|BRK | 252 | 62.4 | 14.7 | 33.0 | 51.3 | 15.6 | 12.8 |

US100 (proxy SPY con gap): {'trades_per_year': 123.5, 'gross_R_per_year_spy_proxy': 21.2, 'cost_R_per_year_low': 1.4, 'cost_R_per_year_high': 2.5, 'notional_x_equity_at_0.20pct_risk_implied_stop': 0.63}

## 4. Potencia: t esperado tras 4 semanas de demo y operaciones necesarias

Frecuencia de los contextos de SPY (% de sesiones): {'SPY ORB-5 |gap|>=0.25 ATR': 49.0, 'SPY ORB-5 inside day': 10.1, 'SPY Open Drive 10:00': 16.0}

| setup | mean_R | sd_R | t_after_4w_demo | trades_for_t2 | trades_for_t3 | trades_per_year | years_for_t3 |
|---|---|---|---|---|---|---|---|
| BTCUSDT|NY|DIR gross | 0.3 | 3.17 | 0.42 | 448 | 1007 | 252 | 4.0 |
| BTCUSDT|NY|DIR net mixed 9 pb (same sd) | 0.043 | 3.17 | 0.06 | 22111 | 49749 | 252 | 197.4 |
| ETHUSDT|NY|DIR gross | 0.357 | 3.53 | 0.45 | 390 | 878 | 252 | 3.5 |
| ETHUSDT|NY|DIR net mixed 9 pb (same sd) | 0.141 | 3.53 | 0.18 | 2492 | 5606 | 252 | 22.2 |
| BTCUSDT|NY|BRK gross | 0.231 | 2.36 | 0.44 | 418 | 940 | 252 | 3.7 |
| BTCUSDT|NY|BRK net mixed 9 pb (same sd) | 0.073 | 2.36 | 0.14 | 4186 | 9418 | 252 | 37.4 |
| ETHUSDT|NY|BRK gross | 0.248 | 2.37 | 0.47 | 367 | 825 | 252 | 3.3 |
| ETHUSDT|NY|BRK net mixed 9 pb (same sd) | 0.117 | 2.37 | 0.22 | 1648 | 3708 | 252 | 14.7 |
| SPY ORB-5 |gap|>=0.25 ATR | 0.172 | 2.43 | 0.22 | 798 | 1795 | 123.5 | 14.5 |
| SPY ORB-5 inside day | 0.361 | 2.69 | 0.19 | 222 | 500 | 25.4 | 19.7 |
| SPY Open Drive 10:00 | 0.206 | 1.46 | 0.25 | 200 | 450 | 40.2 | 11.2 |

## 5. Tamaños mínimos frente a la excepción de 100 USD

- {'case': 'BTCUSDT|NY|DIR min notional 100 USDT, risk 0.20%', 'equity_needed_usdt': 235}
- {'case': 'BTCUSDT|NY|DIR min notional 100 USDT, risk 0.25%', 'equity_needed_usdt': 188}
- {'case': 'BTCUSDT|NY|DIR with 100 USDT equity at min notional', 'risk_pct_of_equity': 0.47, 'exceeds_code_ceiling_0.5pct': False}
- {'case': 'BTCUSDT|NY|BRK min notional 100 USDT, risk 0.20%', 'equity_needed_usdt': 326}
- {'case': 'BTCUSDT|NY|BRK min notional 100 USDT, risk 0.25%', 'equity_needed_usdt': 261}
- {'case': 'BTCUSDT|NY|BRK with 100 USDT equity at min notional', 'risk_pct_of_equity': 0.65, 'exceeds_code_ceiling_0.5pct': True}
- {'case': 'ETHUSDT|NY|DIR with 100 USDT equity, risk 0.25% at median stop', 'notional_needed_usdt': 44.3, 'note': 'fits only if ETHUSDT perp MIN_NOTIONAL is below this [VERIFICAR exchangeInfo]'}
- {'case': 'ETHUSDT|NY|BRK with 100 USDT equity, risk 0.25% at median stop', 'notional_needed_usdt': 30.9, 'note': 'fits only if ETHUSDT perp MIN_NOTIONAL is below this [VERIFICAR exchangeInfo]'}
- {'case': 'US100 0.01 lot (~282 USD notional) on 100 USD equity', 'effective_leverage_x': 2.82, 'fits_no_leverage_exception': False}
