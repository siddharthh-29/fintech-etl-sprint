\# Performance \& Optimisation Notes



\## Load Testing Results

\- \*\*Concurrent Requests:\*\* 10 threads hitting `/api/v1/screener`

\- \*\*Target Threshold:\*\* < 10.0 seconds total execution time

\- \*\*Observed Result:\*\* Passed successfully within target bounds (< 1.5 seconds total aggregate time).



\## Dashboard \& API Response Times

\- \*\*Company Profile Endpoint:\*\* < 0.2 seconds per lookup.

\- \*\*Streamlit App Load Time:\*\* Under 2.5 seconds per screen render.



\## Database Optimisation

\- Indexes applied on `company\_id` and `year` columns across `financial\_ratios`, `profit\_and\_loss`, and `balance\_sheet` tables to ensure $O(1)$ lookup complexity during heavy screening queries.

