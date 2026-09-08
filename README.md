<a id="readme-top"></a>

<h1 align="center">
  <b>AdventureWorks Dashboard</b>
</h1>

<p align="center">
  A Power BI sales report and semantic model over the AdventureWorks sample dataset, published as a Power BI Project (PBIP) so the model can be read and reviewed as text.
</p>

<p align="center">
  <a href="https://powerbi.microsoft.com"><img src="https://img.shields.io/badge/Power_BI-Desktop-F2C811?style=for-the-badge&logo=powerbi&logoColor=black" alt="Power BI" /></a>
  <a href="https://learn.microsoft.com/en-us/analysis-services/tmdl/tmdl-overview"><img src="https://img.shields.io/badge/TMDL-semantic_model-0078D4?style=for-the-badge" alt="TMDL" /></a>
  <a href="https://learn.microsoft.com/en-us/dax/"><img src="https://img.shields.io/badge/DAX-46_measures-107C10?style=for-the-badge" alt="DAX" /></a>
  <a href="https://learn.microsoft.com/en-us/powerquery-m/"><img src="https://img.shields.io/badge/Power_Query-M-742774?style=for-the-badge" alt="Power Query M" /></a>
</p>

---

## What this is

A single-fact star schema over 121,253 AdventureWorks order lines and $109.8M of revenue, with a five page report on top of it.

The model is committed as TMDL, not as a `.pbix`. That means the tables, relationships, Power Query steps and all 46 DAX measures are plain text files you can read in the browser without opening Power BI.

Start here:

| Document | What it covers |
|---|---|
| [`adventureworks-sales/README.md`](adventureworks-sales/README.md) | Project overview, data sources, report pages, how to open it |
| [`docs/model.md`](adventureworks-sales/docs/model.md) | ERD, relationships, design decisions, known weaknesses |
| [`docs/data-dictionary.md`](adventureworks-sales/docs/data-dictionary.md) | Every table and column |
| [`docs/measures.md`](adventureworks-sales/docs/measures.md) | All 46 measures with their DAX |

## The short version

The report was built in mid 2025 while moving from QlikSense to Power BI, with most of the effort on the interface: custom SVG navigation, inline sparkline measures, KPI cards with year over year deltas.

It was rebuilt in September 2026 to bring the model up to the same standard. The rebuild found that the original Power Query filtered `CustomerKey = -1`, which maps exactly onto the Reseller sales channel. The model was discarding 60,855 of 121,253 rows and $80.5M of revenue, and reporting the remaining $29.4M as total sales.

| Channel | Rows | Sales Amount |
|---|---|---|
| Internet | 60,398 | $29,358,677 |
| Reseller | 60,855 | $80,450,597 |
| **Total** | **121,253** | **$109,809,274** |

Channel is now an explicit dimension, so scoping a page to one channel is a visible filter rather than a hidden step in Power Query. The full account is in [`docs/model.md`](adventureworks-sales/docs/model.md#the-reseller-problem).

## Repository layout

```
adventureworks-sales/     The Power BI project, model, data and docs
  docs/                   Modelling rationale, data dictionary, measures
README.md                 You are here
```

<p align="right">(<a href="#readme-top">back to top</a>)</p>
