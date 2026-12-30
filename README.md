# E-commerce sales & customer analytics

How do delivery delays relate to ratings and repeat purchases?

**Synthetic portfolio study** · 5,000 unique records from 2025. All relationships reflect simulation choices. No personal records or external API calls.

## Explore

Download and extract this repository. Open **dashboard.html** in a browser. Select a region or period and compare groups. All figures respond to the same filters. The dashboard runs offline.

## What the sample shows

Each row represents one order. Delivered orders alone generate INR revenue and ratings. Delivery after day five is late. The simulation lowers late ratings by design. Query 2 compares second purchases by first delivered order, with less follow-up for late-year buyers. It cannot establish causation. Format Fulfillment as a percentage.

First rows of the unfiltered SQL result, in query order

```csv
delivery,orders,mean_rating,revenue
On time,2734,4.31,12371650
Late,1548,3.3,7215232
Unfulfilled,718,,0
```

## Reproduce

From this directory with Python 3.11 or 3.12

```sh
python -m pip install -r requirements.txt
python run.py
```

The script overwrites generated files. It creates raw.csv with 25 duplicate exports, normalizes area labels, validates the data, writes facts.csv and executes analysis.sql in SQLite to produce numbered summary CSVs. It embeds the cleaned records in template.html to regenerate dashboard.html. Edit the template to change the design. The SQL also targets PostgreSQL using the same facts table and numeric types for quantities and amounts.

## Power BI Desktop

1. Import facts.csv as **facts**. Set event_date to Date, month to Text and id to Whole number. Keep amounts and coordinates numeric.
2. Add each line of measures.dax separately with Modeling → New measure. Place each measure on a card.
3. Add slicers for area, month, category, delivery. Plot the first measure by month sorted ascending. Build a matrix with the row hierarchy delivery → category → area and enable drill down. Compare the remaining measures at each level.
4. Check unfiltered numbers against the SQL summaries and browser dashboard before saving the report. The repository supplies build instructions and measures, without a native PBIX file.
