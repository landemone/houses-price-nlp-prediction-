# EDA Report — {{dataset_name}}

- Generated: {{timestamp}}
- Source: `{{input_path}}`
- Rows: {{n_rows}} | Columns: {{n_cols}}

## Schema

| Column | Dtype | Null % | Notes |
|--------|-------|-------:|-------|
{{schema_rows}}

## Target distribution

{{target_distribution_table}}

![Target distribution]({{target_distribution_fig}})

## Text length

- Mean chars: {{mean_chars}}
- Median chars: {{median_chars}}
- p95 chars: {{p95_chars}}
- Mean words: {{mean_words}}

![Text length histogram]({{length_histogram_fig}})

## Risks / observations

{{risks_bullets}}
