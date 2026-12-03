---
title: How tools meet the contract
nav_title: Survey of tools
url: /contract/survey/
weight: 0
label: Contract · Survey
lede: Fourteen historical and contemporary tools, measured against the fourteen expectations, with a source for every finding.
description: A survey of fourteen historical and contemporary data engineering tools against the fourteen expectations of the data engineering contract, made in December 2026 from each vendor's documentation.
---

This survey supports [The data engineering contract](/contract/#how-tools-have-met-them). It measures fourteen tools against the [fourteen expectations](/contract/#fourteen-expectations), with [Kimball's standards](/contract/survey/kimball/) as the measure. It was made in December 2026 from each vendor's own documentation. Each tool is measured within its own scope: what it is meant to offer. An ingestion service is not faulted for leaving transformation to others, nor a database for leaving change detection to the tools that run on it. Each tool has a page of its own, with the scope assessed, a grade for every expectation, and a link to every source. Tools change; where a finding is out of date, the source will show it.

Orchestrators such as Airflow, Dagster and Prefect are not included. They run the code that loads data, and leave these expectations to it.

## Summary

● meets it in full · ◐ partial · ○ by hand or not supported · – outside its scope.

| Tool | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | Meets | Partial | In scope |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Historical** | | | | | | | | | | | | | | | | | |
| [Teradata](/contract/survey/teradata/) | ◐ | ● | ◐ | ◐ | – | – | – | ◐ | ◐ | ◐ | – | – | – | – | 1 | 6 | 7 |
| [Oracle (with Oracle Data Integrator)](/contract/survey/oracle/) | ● | ● | ◐ | ● | ○ | ◐ | ◐ | ◐ | ◐ | ◐ | ● | ● | ◐ | ◐ | 5 | 8 | 14 |
| [SQL Server with SSIS](/contract/survey/sql-server-ssis/) | ● | ● | ◐ | ○ | ○ | ◐ | ◐ | ◐ | ● | ◐ | ● | ● | ◐ | ○ | 5 | 6 | 14 |
| [Informatica PowerCenter](/contract/survey/informatica-powercenter/) | ◐ | ● | ● | ● | ○ | ◐ | ○ | ◐ | ● | ◐ | ● | ● | ● | ● | 8 | 4 | 14 |
| [IBM DataStage](/contract/survey/ibm-datastage/) | ◐ | ● | ● | ● | ○ | ◐ | ◐ | ◐ | ● | ◐ | ● | ● | ○ | ● | 7 | 5 | 14 |
| **Contemporary** | | | | | | | | | | | | | | | | | |
| [dbt](/contract/survey/dbt/) | ◐ | ● | ○ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ● | ● | ● | ◐ | ● | 5 | 8 | 14 |
| [SQLMesh](/contract/survey/sqlmesh/) | ◐ | ◐ | ○ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ● | ● | ● | ● | ● | 5 | 8 | 14 |
| [Dataform](/contract/survey/dataform/) | ◐ | ◐ | ○ | ○ | ◐ | ○ | ◐ | ○ | ◐ | ● | ● | ● | ○ | ● | 4 | 5 | 14 |
| [Snowflake](/contract/survey/snowflake/) | ● | ◐ | ◐ | ◐ | ◐ | ◐ | ● | ◐ | ● | ● | ● | ● | ● | ● | 8 | 6 | 14 |
| [Databricks Lakeflow](/contract/survey/databricks-lakeflow/) | ● | ● | ○ | ◐ | ◐ | ◐ | ◐ | ◐ | ● | ● | ● | ◐ | ● | ● | 7 | 6 | 14 |
| [Power Query](/contract/survey/power-query/) | ● | ◐ | ○ | ○ | ◐ | ◐ | ◐ | – | ◐ | ● | ● | ● | ◐ | ○ | 4 | 6 | 13 |
| [Azure and Fabric Data Factory](/contract/survey/azure-and-fabric-data-factory/) | ◐ | ● | ◐ | ◐ | ○ | ○ | ◐ | ◐ | ◐ | ◐ | ● | ● | ◐ | ◐ | 3 | 9 | 14 |
| [Fivetran](/contract/survey/fivetran/) | ○ | ● | – | – | ◐ | ◐ | ● | ● | ● | ● | ● | ● | ● | ● | 9 | 2 | 12 |
| [Estuary](/contract/survey/estuary/) | ● | ● | – | – | ◐ | ◐ | ● | ◐ | ● | ● | ● | ◐ | ● | ● | 8 | 4 | 12 |

The columns are the fourteen expectations:

1. Stage, then apply in one step
2. Enforce the declared shape
3. Reject a row that breaks a key
4. Abort above a limit
5. Guard against abnormal change
6. Write only rows that changed
7. Carry deletes through
8. Keep change datetimes and history
9. Record each load
10. Make a rerun safe
11. Order the work by its dependencies
12. Contain a failure
13. Keep the resume point
14. Test the data

To meet an expectation in full, a tool must provide it built in or by configuration, for every table it manages, in every mode of load. **Partial** means it holds only for some kinds of object, or some modes of load, within the tool's own scope. An expectation outside a tool's scope is not counted; **In scope** gives how many are. Expectations 3 and 4 are graded against the contract's bad row only: a duplicate on a primary or unique key, or a null in a required column. The counts weigh every expectation equally, which they are not.

## What the survey found

**No tool meets every expectation within its scope.** The most any meets in full is nine. Most of the rest are partial: within what the tool sets out to do, the feature exists for one kind of object or one mode of load, but not for the others. dbt, for example, keeps the datetime a row changed in a snapshot, but not in an ordinary table.

**Loading.** The historical tools set aside the rows the database refused for a duplicate key or a null, kept them with the reason, and loaded the rest; above a limit, they stopped. Among today's tools, a duplicate is more often loaded, because keys are not enforced, or merged into the existing row by an incremental model. The ingestion services are the exception by design: their sources define the keys, and a repeated key is a newer version of the row. Where today's tools stop a load, they stop on the first violation. Most historical tools committed in batches as they loaded; today, publishing in one step is common for a single statement or model. No tool guards against a load changing an abnormal share of a table. Several now guard against an accidental rebuild, if the engineer asks.

**Change and history.** Comparing rows to write only what changed was a stage in the older ETL tools, placed in the jobs that needed it. Today it survives mainly inside history objects, such as dbt snapshots, SQLMesh type 2 models and Lakeflow change capture from snapshots; ordinary incremental loads rewrite every matched row. Deletes and history are carried by the engines' temporal features, by change streams, and by the ingestion services for the data they copy in.

**Running.** Recording loads, ordering by dependencies, containing a failure and testing the data are where today's tools are strongest. Dependencies are inferred from the code rather than declared by hand, and a failure commonly skips only what depends on it. Tests are built in widely, though most run after the table is written. Resume points are kept by Snowflake streams, SQLMesh and the ingestion services, and are still written by hand in classic dbt and Dataform incremental models.

## How the survey was made

Each tool was graded on each expectation as **built in** (by default, or as a core feature), **by configuration** (a documented setting provides it), **partial**, **by hand** (possible only if the engineer writes it), **not supported**, or **outside its scope** (left, by the tool's design, to another system). Every grade states its scope: the modes of load, from the first load through incremental loads, a rebuild and a rerun, and the kinds of object it holds for.

Every finding was checked against the vendor's documentation. Where a page could not be read in full, the note says so, and the finding rests on the vendor's text as quoted elsewhere. This applies to most Teradata and Informatica PowerCenter findings.
