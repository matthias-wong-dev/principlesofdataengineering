---
title: "Kimball's standards"
url: "/contract/survey/kimball/"
weight: 1
label: "Survey \u00b7 Reference"
lede: "The ETL subsystems and data quality architecture that the survey uses as its reference."
description: "What Ralph Kimball's subsystems of ETL and architecture for data quality describe for each of the fifteen expectations of the data engineering contract."
---

Ralph Kimball and his colleagues described the work of loading a data warehouse as a set of ETL subsystems. *The Data Warehouse ETL Toolkit* (Kimball and Caserta, 2004) listed 38. In 2007, [The Subsystems of ETL Revisited](https://www.kimballgroup.com/2007/10/subsystems-of-etl-revisited/) reorganised them into 34, in four groups. In the same year, [An Architecture for Data Quality](https://www.kimballgroup.com/2007/10/white-paper-an-architecture-for-data-quality/) described quality screens and the [error event schema](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/error-event-schema/).

This page sets out what Kimball describes for each of the fifteen expectations. It is the reference for the survey.

## The 34 subsystems

**Extracting**

1. Data profiling
2. Change data capture
3. Extract system

**Cleaning and conforming**

4. Data cleansing system
5. Error event tracking
6. Audit dimension creation
7. Deduplication
8. Data conformance

**Delivering**

9. Slowly changing dimension manager
10. Surrogate key generator
11. Hierarchy manager
12. Special dimensions manager
13. Fact table builders
14. Surrogate key pipeline
15. Multi-valued bridge table builder
16. Late arriving data handler
17. Dimension manager
18. Fact table provider
19. Aggregate builder
20. OLAP cube builder
21. Data propagation manager

**Managing**

22. Job scheduler
23. Backup system
24. Recovery and restart
25. Version control
26. Version migration
27. Workflow monitor
28. Sorting
29. Lineage and dependency
30. Problem escalation
31. Parallelising and pipelining
32. Security
33. Compliance manager
34. Metadata repository

## The fifteen expectations

| Expectation | What Kimball describes | Sources |
|---|---|---|
| 1. Validate in staging before writing to the target | The architecture separates the back-room ETL environment from the front-room presentation area that users query; cleaning and conforming happen in the back room, and data is delivered to the presentation area afterwards. Physically staging data to disk is treated as a design decision, justified for a compare-based CDC, archiving, or "a recovery/restart point ... in the event the ETL job fails in midstream". Subsystem 24 (recovery and restart) covers "restarting a process in the event of failure". We found no prescription of a single atomic publish step in the Kimball Group pages; the books were not checked. Scope: back-room/front-room separation and staging as a restart point apply to all loads; how a rerun avoids double-loading is not specified. | [1](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/technical-dw-bi-system-architecture/) [2](https://www.kimballgroup.com/2009/10/six-key-decisions-for-etl-architectures/) [3](https://www.kimballgroup.com/2007/10/subsystems-of-etl-revisited/) |
| 2. Enforce keys and required columns | Quality screens are "diagnostic filters in the back room ETL data flow pipelines", in three types (following Jack Olson): column screens (e.g. value not null, from a fixed list, within a range, fits a pattern such as Z9999), structure screens (a combination of fields must implement a primary key, foreign key/primary key relationships, hierarchies) and business rule screens. The ETL Toolkit's chapter 4 has matching sections "Column Property Enforcement" and "Structure Enforcement" (from its table of contents). Scope: screens apply to all loads and all table types (dimension and fact). | [1](https://www.kimballgroup.com/wp-content/uploads/2007/10/An-Architecture-for-Data-Quality1.pdf) [2](https://www.oreilly.com/library/view/the-data-warehouse/9780764567575/ch04.html) |
| 3. Reject rows with a duplicate key or a null, with the reason | Subsystem 4 (data cleansing) and subsystem 5 (error event tracking). Every screen failure is recorded in an error event schema: an error event fact table with one row per error event (date, batch, screen, severity score) and an error event detail fact table with one row per field involved (table, record identifier, field, error condition). That gives each bad record a kept row and a reason. Note that Kimball prefers tagging bad data (via the audit dimension) and passing it through over diverting it: a suspense file "is often a poor solution" because the rows are missing until fixed. Scope: all loads and all table types. | [1](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/error-event-schema/) [2](https://www.kimballgroup.com/2007/10/subsystems-of-etl-revisited/) |
| 4. Abort when rejected rows exceed a threshold | Each screen records a severity score and has an "exception action": "halting the process; 2) sending the offending record(s) to a suspense file for later processing; and 3) merely tagging the data and passing it through". "Aggregate threshold" business rule screens throw an error only after a threshold of suspect records is reached. Leaving the target unchanged when the process halts is not specified. Scope: all loads and all table types; target state after a halt is not addressed in any mode. | [1](https://www.kimballgroup.com/2009/10/six-key-decisions-for-etl-architectures/) |
| 5. Abort when changed rows exceed a threshold | Business rule screens include value rules that compare a load with history, e.g. "Verify that the total number of orders for each major category of inventory does not vary month-to-month by more than 10%", and the white paper gives a SQL screen that flags each incoming value more than 3 standard deviations from its historical mean. These check incoming data volumes and values; a guard on the share of target rows a load deletes or updates is not discussed. Scope: the history-comparison screens apply to incremental loads of fact data (the example is daily sales). | White paper pp. 9, 17–18 (PDF above) |
| 6. Block unplanned rebuilds | Protection against an accidental full rebuild is not discussed, and reload from scratch is not treated as a controlled operation. Subsystem 23 (backup) backs up the ETL environment "for recovery, restart and archival purposes". Scope: not addressed for any mode. | [1](https://www.kimballgroup.com/2007/10/subsystems-of-etl-revisited/) |
| 7. Compare rows, and write only those that changed | Subsystem 2 (CDC) "isolates the changes that occurred in the source system". One CDC method "requires a compare of the current copy of the source table to the prior copy of the same table". Subsystem 9 (SCD manager) applies type 1/type 2 logic to changed attributes. The per-row CRC/hash comparison is from the books (not re-checked). Scope: comparison is prescribed for dimension tables (SCD manager) and for snapshot-diff CDC sources; fact tables are normally appended, not compared. Columns compared: Kimball Design Tip #2 ("Use CRC Code for Change Data Capture", c. 2000, reproduced in the Kimball Group Reader; not found on kimballgroup.com) prescribes one CRC per whole incoming record compared with the prior run's CRC on the natural key, i.e. all columns, then a field-by-field check only for changed rows. | [1](https://www.kimballgroup.com/2007/10/subsystems-of-etl-revisited/) [2](https://www.kimballgroup.com/2009/10/six-key-decisions-for-etl-architectures/) |
| 8. Apply deletes to the target and its dependants | The ETL Toolkit has a section "Detecting Deleted or Overwritten Fact Records at the Source" (ch. 3, p. 111). Treatment is brief, and practitioners describe Kimball's coverage of deletes as thin. Propagating deletes downstream is not systematically prescribed. Scope: discussed only for fact records at extract (ETL Toolkit ch. 3); dimensions and downstream tables are not covered. | [1](https://www.oreilly.com/library/view/the-data-warehouse/9780764567575/) |
| 9. Record insert, update and delete datetimes on every row | A type 2 dimension row carries at least three extra columns: row effective date/time, row expiration date/time and current row indicator. Subsystem 6 (audit dimension) attaches load metadata (process, time, quality indicators) to each fact row. Scope: per-row effective/expiration datetimes are prescribed for type 2 dimension tables only; fact tables get batch-level audit-dimension timestamps (extract/clean/conform) and a "record modified" flag, not per-row insert/update datetimes. | [1](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/type-2/) [2](https://www.kimballgroup.com/2014/03/design-tip-164-built-your-audit-dimension/) |
| 10. Keep prior versions where history is declared | Subsystem 9 (SCD manager) covers Types 1, 2, 3 and hybrids; a type 2 change adds a new row version. Subsystem 10 (surrogate key generator) assigns meaningless integer keys independent of source keys, and each type 2 version gets a new surrogate key. Scope: prior versions are prescribed for dimension attributes declared type 2. | [1](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/type-2/) |
| 11. Log each load's outcome and row counts | The audit dimension (6) records per-load metadata and data quality indicators. The workflow monitor (27) ensures loads run efficiently and on time; the white paper's batch dimension takes from it the batch start/end times, "total number of records processed", screen tests performed and errors per batch run. Lineage and dependency (29) and the metadata repository (34, process, technical and business metadata) cover the catalogue. Scope: all loads and table types; per-row audit context for fact tables. | [1](https://www.kimballgroup.com/2007/10/subsystems-of-etl-revisited/) |
| 12. Run loads in dependency order | Subsystem 22 (job scheduler) "reliably manages the ETL execution strategy, including the relationships and dependencies between ETL jobs", for example dimensions before facts via the surrogate key pipeline (14). Subsystem 29 (lineage and dependency analyzer) records what depends on what. Whether the dependencies are inferred or declared is not specified. Scope: all jobs. | [1](https://www.kimballgroup.com/2007/10/subsystems-of-etl-revisited/) |
| 13. On failure, skip only dependent loads | The job scheduler (22) manages dependencies between jobs, and problem escalation (30) "elevates ETL problems to appropriate levels for resolution". Skipping only the descendants of a failure is not stated as such. Scope: all jobs. | [1](https://www.kimballgroup.com/2007/10/subsystems-of-etl-revisited/) |
| 14. Advance the bookmark only on success | Subsystem 2 (CDC) transfers "the data that has been changed since the last load", and the mechanism "must be absolutely fool proof — all changed data must be identified", noting that source updates can happen outside the application. The list of options (audit columns, timed extracts, full diff compare, log scraping, message-queue monitoring) is from the Lifecycle Toolkit and was not re-checked. Where the bookmark is stored is not specified. Scope: incremental loads; the initial historic load needs no CDC. | [1](https://www.kimballgroup.com/2009/10/six-key-decisions-for-etl-architectures/) |
| 15. Run data tests and keep failing rows | Data quality screens are the tests: "A quality screen is simply a test, implemented at any point in the ETL or data migration processes." Failures are stored as rows in the error event schema, a time series used to measure quality (even to Six Sigma levels) by source, module and error type. Subsystem 1 (data profiling) is run before design to set expectations. Expected-vs-actual comparison of a whole table, and tests that still run when loads fail, are not specified as such. Scope: all loads and table types; screens run within the ETL flow, so they do not run if the load stops before them. | [1](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/error-event-schema/) |
