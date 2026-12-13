# Verified findings from the supplied dataset

All results below were recalculated from `hotel_bookings.csv` using the cleaning rules in the notebook.

## Data preparation
- Original rows: **119,390**
- Exact duplicate rows removed: **31,994**
- Zero-guest rows removed after deduplication: **166**
- Rows retained: **87,230**
- Completed stays (all years, `reservation_status = Check-Out`): **63,221**
- Cancellation/no-show outcome rate (`is_canceled`): **27.5%**

## Business question 1: cancellation/no-show outcomes

In this dataset, `is_canceled = 1` includes both `Canceled` and `No-Show` reservation statuses. The rates below are therefore labelled cancellation/no-show outcome rates.

### By hotel type

| Hotel | Outcome rate |
|---|---:|
| City Hotel | 30.1% |
| Resort Hotel | 23.5% |

### By booking lead time

| Lead-time band | Outcome rate |
|---|---:|
| 0–7 days | 8.4% |
| 8–30 days | 25.4% |
| 31–90 days | 32.0% |
| 91–180 days | 35.0% |
| 181+ days | 39.7% |

### By market segment (excluding two `Undefined` records)

| Market segment | Outcome rate |
|---|---:|
| Online TA | 35.4% |
| Groups | 27.1% |
| Aviation | 19.9% |
| Offline TA/TO | 14.8% |
| Direct | 14.7% |
| Complementary | 12.3% |
| Corporate | 12.1% |

## Business question 2: 2016 completed stays and estimated room revenue

2016 is the only complete calendar year in the dataset, so the monthly comparisons below use 2016 only. Completed stays are defined by `reservation_status = Check-Out`. Estimated room revenue is `ADR × total nights` for completed stays with positive nights and non-negative ADR.

| Month | Completed stays | Estimated room revenue (dataset units) |
|---|---:|---:|
| January | 1,548 | 241,553.99 |
| February | 2,273 | 440,836.08 |
| March | 2,940 | 680,787.80 |
| April | 2,754 | 766,980.98 |
| May | 2,836 | 889,633.61 |
| June | 2,604 | 996,070.47 |
| July | 2,754 | 1,434,902.82 |
| August | 2,973 | 1,721,905.09 |
| September | 2,772 | 1,105,112.10 |
| October | 3,025 | 900,186.84 |
| November | 2,502 | 624,912.87 |
| December | 2,132 | 578,476.71 |

### Estimated room revenue by hotel type (2016)

| Hotel | Estimated room revenue (dataset units) |
|---|---:|
| City Hotel | 5,906,979.99 |
| Resort Hotel | 4,474,379.37 |

### Main descriptive observations
- City Hotel has a higher cancellation/no-show outcome rate than Resort Hotel (30.1% versus 23.5%).
- The cancellation/no-show outcome rate rises across the displayed lead-time groups, from 8.4% for 0–7 days to 39.7% for 181+ days.
- Online TA has the highest cancellation/no-show outcome rate among the displayed market segments (35.4%). Segment sample sizes should be considered.
- In 2016, October had the highest number of completed stays (3,025); January had the lowest (1,548).
- In 2016, August had the highest estimated room revenue (1,721,905.09 dataset units); January had the lowest (241,553.99 dataset units).
- In 2016, City Hotel generated an estimated room revenue proxy of 5,906,979.99 dataset units, versus 4,474,379.37 for Resort Hotel.

## Limitations
- The dataset covers arrivals from 2015 to 2017. 2015 and 2017 are partial calendar years; 2016 is used for complete month-to-month comparisons.
- The data is observational. Associations do not establish cause and effect.
- The `is_canceled` flag groups both Canceled and No-Show outcomes as 1.
- Estimated room revenue is a proxy, not audited revenue or profit. The dataset does not provide verified room-level transactions, operating costs or profit.
- Small market segments can produce unstable rates.
- Results describe the historical dataset, not current hotel-market conditions.
