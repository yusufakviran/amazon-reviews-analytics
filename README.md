# Amazon Review Analytics Platform

> End-to-end review analytics pipeline on MongoDB — NLP sentiment analysis, interactive dashboards.

**Status:** 🚧 In Progress

---

## Overview

This project analyzes Amazon product reviews using a full data engineering and analytics pipeline:
MongoDB Atlas for storage, Python for NLP/EDA, and Plotly + Power BI for visualization.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Database | MongoDB Atlas (M0 Free Tier) |
| Language | Python 3.11 |
| DB Driver | pymongo |
| Data Processing | pandas |
| NLP | NLTK, TextBlob |
| Visualization | Plotly (interactive HTML) |
| BI Dashboard | Power BI |

## Project Structure

```
AmazonReviews/
├── data/           # Raw dataset files (not tracked in git)
├── notebooks/      # Exploratory analysis notebooks
├── scripts/        # Python pipeline scripts
├── dashboards/     # Plotly HTML output
└── exports/        # CSV exports for Power BI
```

---

*Full documentation coming soon.*
