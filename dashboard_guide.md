# Power BI dashboard (build in Power BI Desktop)
1. Get data > Text/CSV > `outputs/prices_clean.csv` (name it `prices`) and `outputs/model_scores.csv` (name it `scores`).
2. Create these as new measures, one at a time:
```
Average Price = AVERAGE(prices[price])
Latest Month = MAX(prices[month])
Latest Price = VAR d = [Latest Month] RETURN CALCULATE([Average Price], prices[month] = d)
Alert Months = SUM(prices[alert])
Average MAPE = AVERAGE(scores[mape])
```
3. Page 1 Trends: line chart of Average Price by month, legend commodity; slicers for commodity and month.
4. Page 2 Alerts: cards (Latest Price, Alert Months), table of alert rows by month and commodity.
5. Page 3 Forecast: matrix of commodity x model with Average MAPE. Lower is better.
6. Save as `powerbi/Price_Watch.pbix` and add screenshots to the README.
