# 📊 Superstore Executive BI Dashboard

**Assignment 3 — Business Intelligence & Data Mining (BIDM), Section 5**

An interactive executive dashboard built with **Streamlit** and **Plotly** over the
real **Sample Superstore** retail dataset (9,994 order lines, 2015–2018).
Filter the data cube live, watch KPIs and charts update instantly, read the
auto-generated insight, and export the filtered rows to CSV.

🔗 **Live app (Streamlit Cloud):** <PASTE STREAMLIT CLOUD URL HERE>
🔗 **Live interactive report (GitHub Pages):** https://mostafa-el3shry.github.io/superstore-bi-dashboard/

## ✨ Features

- **4 sidebar filters** — Region, Category, Segment and Order-Date range, with
  empty-state handling (a warning + safe stop when no rows match).
- **5 KPI cards** — Total Sales, Total Profit, Profit Margin %, Orders and
  Average Order Value, each with a delta vs. the previous equal-length period.
- **4 interactive Plotly charts** —
  1. Monthly revenue trend with a dual-axis profit-margin line,
  2. Sub-category ranking bar colored by margin,
  3. Discount-vs-Profit bubble scatter with OLS trendlines per category,
  4. Sales-mix donut by customer segment.
- **Automated insight callout** generated from the current filter selection,
  plus a loss-making sub-category warning when one exists.
- **Filtered CSV download** button and a custom dark theme
  (`.streamlit/config.toml`).

## 📁 Project structure

```
├── app.py                  # the Streamlit app
├── data/
│   └── superstore.csv      # dataset (loaded via relative path + @st.cache_data)
├── .streamlit/
│   └── config.toml         # custom theme
├── requirements.txt
├── .gitignore
└── README.md
```

## 🚀 Run locally

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## ☁️ Deploy (Streamlit Community Cloud)

1. Push this repo to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) → **New app**.
3. Pick the repo, branch `main`, file `app.py` → **Deploy**.
4. Paste the live URL at the top of this README.

## 📸 Screenshots

![Desktop view](screenshots/desktop.png)

![Mobile view](screenshots/mobile.png)

## 💡 Business recommendations

1. **Stop bleeding on Tables and Bookcases.** Both sub-categories are net
   loss-makers (Tables ≈ -$17.7k, Bookcases ≈ -$3.5k). Renegotiate supplier
   costs or delist the worst SKUs.
2. **Cap discounts at 30%.** Orders discounted 30%+ destroy ≈ $135k of profit
   overall. Set an approval rule for any discount above 20–30%.
3. **Double down on Technology and the Consumer segment in Q4.** Technology is
   the largest, highest-margin category (17.4% margin), Consumer drives 50.6%
   of sales, and November is the peak revenue month — concentrate marketing
   spend there.
