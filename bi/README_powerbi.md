# One-page Power BI report

1. Open Power BI Desktop. Choose Get data → Text/CSV. Import the five files in
   exports with their filename stems as table names. Set month to Date,
   IDs and orders to Whole number, and probability, spend and sales to Decimal.
2. In Power Query, merge customers with segments on customer_id. Expand only
   segment. Check one row per ID. Keep the original segments query for reference.
3. In Model view remove automatic links. Connect customers[customer_id] to
   sales_monthly[customer_id] and churn_scores[customer_id] as one-to-many
   with single-direction filters from customers. Leave feature_importance and
   the original segments table disconnected. Use both slicers from customers.
4. Add each definition from measures.dax separately with New measure. Add
   Risk Band with New column in churn_scores. Format rates as percentages
   and money as GBP. Risk Band reproduces the exported risk_band field.
5. Place country and segment slicers at the top. Use cards for Active Customers,
   High Risk Customers and Revenue at Risk. The last card counts high-risk
   buyers' previous 90 days of gross purchases. No future loss is implied.
6. A line shows how Total Sales changes by month. Use the raw month field,
   not the hierarchy, and sort ascending. Put Sales Month over Month in
   tooltips. A horizontal bar chart compares Average Risk Score by segment.
7. Put a table below the charts with customer_id, segment, probability, recency,
   frequency and action from churn_scores. Filter this visual to High and sort
   probability descending. Label the page with the source shown in the preview.
8. Check totals against reports/dashboard_preview.html. Use Refresh after a
   rebuild. The full-period cards cover identified buyers before the cutoff.
   Churn Rate is observed inactivity. Average Risk Score is predicted inactivity.
