# Hotel Booking & Revenue Intelligence

**Course:** Data Analytics  
**Project type:** Python Portfolio Project

This project uses Python to examine booking cancellation/no-show outcomes, completed hotel stays and an estimated room-revenue proxy. It is designed around two business questions.

## Business questions
1. What booking characteristics are associated with cancellation or no-show outcomes?
2. How do completed stays and estimated room revenue vary by month and hotel type?

## Dataset
Hotel Booking Demand dataset from Kaggle: https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand

The source data covers hotel arrivals in 2015–2017. 2016 is the only complete calendar year, so the monthly comparisons use 2016.

## Project files
- `hotel_bookings.csv` — dataset used in the analysis.
- `hotel_booking_analysis.ipynb` — Google Colab/Jupyter notebook containing the analysis and charts.
- `app.py` — interactive Streamlit dashboard.
- `requirements.txt` — dashboard dependencies.
- `DATA_FINDINGS.md` — recalculated findings and limitations.
- `preview_charts/` — static chart previews.

## How to run the notebook in Google Colab
1. Open https://colab.research.google.com/
2. Choose **File → Upload notebook** and select `hotel_booking_analysis.ipynb`.
3. Choose **Runtime → Run all**.
4. When the upload prompt appears, select `hotel_bookings.csv`.
5. Read the summary tables and charts from top to bottom.

## How to run the dashboard locally
Install the required packages:

```bash
pip install -r requirements.txt
```

Start the dashboard:

```bash
streamlit run app.py
```

Keep `hotel_bookings.csv` in the same folder as `app.py`.

## Publish the dashboard
1. Create a public GitHub repository.
2. Upload `app.py`, `hotel_bookings.csv`, `requirements.txt`, the notebook, this README, `DATA_FINDINGS.md` and `preview_charts/`.
3. Open https://share.streamlit.io/ and sign in with GitHub.
4. Create an app, select the repository and `main` branch, and set the main file path to `app.py`.
5. Deploy the app and test the public link in a private/incognito browser window.

## Data preparation
- Exact duplicate rows are removed.
- Missing values in `children` are replaced with zero.
- Records with zero total guests (adults + children + babies) are excluded.
- Total nights and lead-time groups are derived for analysis.
- Completed stays are identified using `reservation_status = Check-Out`.
- The dataset's `is_canceled` field is 1 for both `Canceled` and `No-Show` reservation statuses. Charts using this field are labelled cancellation/no-show outcome rates.
- The two records labelled `Undefined` are excluded from the market-segment comparison.

## Revenue definition and limitations
Estimated room revenue is calculated as `ADR × total nights` for completed `Check-Out` stays with positive nights and non-negative ADR. This is a booking-level estimate, not audited revenue, profit or a verified measure of the hotel's full financial performance. The dataset does not provide verified transaction revenue or costs. The analysis is observational and cannot prove causation. The historical data should not be presented as current market conditions.

## Tools
Python, Pandas, NumPy, Matplotlib, Plotly and Streamlit.
