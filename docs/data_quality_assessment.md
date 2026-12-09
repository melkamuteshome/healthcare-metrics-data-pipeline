# Healthcare Metrics Project
## Data Quality Assessment

### 1. Dataset Inventory
- Total CSV files: 21
- Successfully profiled files: 21
- Master staffing records: 1,325,324
- Master dataset columns: 33
- Reporting period: April 1 - June 30, 2024
- Unique staffing providers: 14,564
- Provider information records: 14,814

### 2. Structural Validation
- Missing master dataset values: 0
- Duplicate composite keys: 0
- Null staffing keys: 0
- Duplicate provider keys: 0
- Invalid dates: 0

### 3. Relationship Validation
- Matched providers: 14,547
- Unmatched providers: 17
- Unmatched staffing records: 1,547
- Provider matching rate: 99.88%

### 4. Business Rule Validation
- Negative resident census: 0
- Negative staffing hours: 0
- Staffing hours reconciliation failures: 0
- Zero resident census records: 320
- Zero staffing with positive census: 2,522
- Invalid certified bed capacity: 0

### 5. HPRD Analysis
- Valid ratio observations: 1,325,004
- Mean daily HPRD: 3.8439
- Median HPRD: 3.6884
- Standard deviation: 1.1923
- Minimum: 0
- Maximum: 193.08
- Statistical upper outlier threshold: 5.8426
- High HPRD outliers: 53,968
- Outliers with five or fewer residents: 1,067
- Outliers with more than five residents: 52,901

### 6. Proposed Data Quality Treatment
- Preserve all raw source records.
- Preserve provider identifiers as strings.
- Use LEFT JOIN for provider enrichment.
- Flag unmatched providers.
- Set HPRD to NULL when resident census is zero.
- Retain and flag zero staffing observations.
- Flag statistical outliers without automatic deletion.
- Use resident-weighted HPRD for aggregate reporting.
- Confirm nursing categories against the data dictionary.

### 7. Limitations
- Provider information is an October 2024 snapshot,
  while staffing data represents Q2 2024.
- Historical bed capacity is not yet verified.
- Individual employee overtime cannot be calculated
  from aggregate daily staffing hours.
- Statistical outliers are not confirmed data errors.
- Project instructions mention 15 supporting files,
- Project instructions mention 15 supporting files,
  but 20 supporting files were discovered.
- Final dataset scope requires confirmation.

### 8. Conclusion
Initial data profiling and validation are complete.
The master dataset is suitable for provisional
analytical modeling with documented quality flags.
Final metric definitions and exception handling
remain subject to design review.

