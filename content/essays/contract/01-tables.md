---
title: Tables
nav_title: Tables
url: /contract/tables/
weight: 1
label: Contract · Sheet 1
lede: The declaration and guarantees for a table, whatever language populates it.
description: The data engineering contract for tables. The declaration header, and what a conforming framework must guarantee once a table's keys are declared.
---

## Scope

A table is a set of rows produced by authored logic: a query, a function, or a program, in any language. The logic returns the rows the table should receive. Everything between those rows and the published table belongs to the framework.

## Declaration

A table declares itself in a header at the top of its file. The header is YAML, and it is the same whether the logic below it is Python, Spark SQL or T-SQL.

```yaml
Table ID: Sales.Order

Description: One row per customer order.

Lineage: Order management system, daily orders extract.

Primary key: Order ID

Unique keys:
  - Order reference

Foreign keys:
  - Customer ID: Sales.Customer[Customer ID]

Not null:
  - Customer ID

Incremental: false
```

In SQL, the header is the opening block comment. In Python, it is the module docstring.

```sql
/*
Table ID: Sales.Order
Description: One row per customer order.
Lineage: Order management system, daily orders extract.
Primary key: Order ID
*/
select [Order ID], [Customer ID], [Order reference], [Order status], [Order amount]
from [Source].[Order];
```

```python
"""
Table ID: Sales.Order
Description: One row per customer order.
Lineage: Order management system, daily orders extract.
Primary key: Order ID
Schema:
  Order ID: string
  Customer ID: string
  Order reference: string
  Order status: string
  Order amount: decimal(18,2)
"""

class Sales__Order(Table):
    def read(self):
        return self.spark.read.table("Source.Order")
```

## Keys

Keys are case-sensitive. An unknown or repeated key is an error, not a warning.

**Identity and description**

| Key | Required | Meaning |
|---|---|---|
| `Table ID` | Yes | The table's identity, as `Schema.Object`. It must agree with the file's name and location. |
| `Description` | Yes | What one row represents. Placeholders such as `tbd` or `n/a` are not a description. |
| `Lineage` | Yes | Where the data comes from, in prose. Lineage describes origin; it does not create a dependency. |
| `Notes` | No | Free text for anything a reader should know. |
| `Revision notes` | No | A list of dated notes recording how the definition has changed. |

**Shape**

| Key | Required | Meaning |
|---|---|---|
| `Schema` | When the shape cannot be inferred | An ordered mapping of column name to type. Required where the framework cannot learn the shape from the logic, as with Python. Where declared, it is authoritative. |
| `Column notes` | No | A note for each column that needs one, keyed by exact column name. |

**Row identity and rules**

| Key | Required | Meaning |
|---|---|---|
| `Primary key` | For an incremental table | The ordered set of columns that identifies a row. Key columns are implicitly not null. |
| `Unique keys` | No | A list of further column sets that must each be unique. None may repeat the primary key. |
| `Foreign keys` | No | Relationships to other tables, as `child columns: Target[parent columns]`. They are recorded, not enforced, and do not order the load. |
| `Not null` | No | Columns that must have a value. Primary-key columns are not repeated here. |
| `Identity` | No | The name of a framework-generated surrogate column. It sits outside `Schema`, and cannot be the primary key, because a later load must be able to match a row from the source. |

**Change**

| Key | Required | Default | Meaning |
|---|---|---|---|
| `Comparison columns` | No | Every non-key column | The columns compared to decide whether a matched row has genuinely changed. Requires a primary key, and may not include key columns. |
| `Incremental` | No | `false` | Whether the logic returns a complete snapshot (`false`) or only candidate changes (`true`). Requires a primary key. |

**Stability**

| Key | Required | Default | Meaning |
|---|---|---|---|
| `Delete percentage threshold` | No | `5` | The largest share of existing rows a single load may delete. `100` disables the check. |
| `Update percentage threshold` | No | `20` | The largest share of existing rows a single load may update. `100` disables the check. |
| `Stability row threshold` | No | `1000000` | The table size at which the percentage checks begin to apply. |

**Lifecycle**

| Key | Required | Default | Meaning |
|---|---|---|---|
| `Dependencies` | No | Inferred | The objects this table reads. When present, it replaces inference; `[]` declares none. See [Pipelines](/contract/pipelines/). |
| `Static` | No | `false` | Load once. After a clean load, ordinary runs skip the table until it is reloaded or rebuilt. |
| `Prohibit rebuild` | No | `false` | When the definition changes, keep the existing data rather than dropping and recreating it. |

A framework may accept further keys for its own platform. It must not change the meaning of these.

## What the logic returns

The authored logic returns rows. What those rows mean depends on the declaration.

| Declaration | The logic returns | Absent rows |
|---|---|---|
| No primary key | The complete table. | Replaced wholesale. |
| Primary key, `Incremental: false` | A complete snapshot. | Deleted. |
| Primary key, `Incremental: true` | Candidate inserts and updates, and optionally the keys of rows to delete. Or nothing, when there is no work. | Kept. Absence is not deletion; only an explicit delete key deletes. |

The returned rows carry business columns only. They must not carry the columns the framework manages.

## Guarantees

A conforming framework must provide every guarantee below, for every table, in every language it supports.

### Stage

**T1. Staging.** The framework must stage the returned rows before modifying the target. The target must not change until the checks below are complete.

**T2. Shape.** Staged rows must contain every declared column and no undeclared one. The framework must not silently coerce, rename, or drop columns to make them fit.

### Check

**T3. Genuine change.** For a keyed table, the framework must classify each staged row by its primary key: an *insert* when the key is new, an *update* when the key exists and a comparison column differs, and *unchanged* otherwise. Unchanged rows must not be written. It follows that loading the same input twice changes nothing the second time.

**T4. Deletes.** For a keyed snapshot, target rows whose keys are absent from staging are deletes. For an incremental table, only the explicitly returned delete keys are deletes. The framework must not treat absence from an incremental return as deletion.

**T5. Stability.** Before writing to a keyed table holding at least `Stability row threshold` rows, the framework must compute the proposed updates and deletes as shares of the existing rows. If either exceeds its threshold, the load must abort, leaving the target unchanged. The framework may allow a single invocation to waive these thresholds explicitly. A waiver must be recorded, and must not persist beyond that invocation.

**T6. Violations.** The framework must reject rows that would break the declaration:

- a null in a primary-key or `Not null` column;
- two staged rows with the same primary key;
- a value in a unique key that is repeated within the staged rows, or that would be repeated in the target once the load is applied.

The last check is against the *final* state. A row keeping its own value is not a violation, and neither is a row taking a value another row is giving up in the same load.

Rejected rows must be kept with the reason for rejection, and must never reach the target. Whether a rejection fails the load or lets the safe rows proceed is the pipeline's fault-tolerance policy (see [Pipelines](/contract/pipelines/)). Either way, the outcome must record that rows were rejected.

### Apply

**T7. Controlled apply.** The framework must apply only the checked deletes, updates and inserts.

**T8. Change datetimes.** The framework must maintain three columns on every row:

| Column | Meaning |
|---|---|
| `Row insert datetime` | When the row, by its primary key, first entered the table. |
| `Row update datetime` | When the row last changed genuinely. |
| `Row delete datetime` | When the row stopped being current. Current rows carry a far-future value such as `9999-12-31`. |

Because unchanged rows are never written, `Row update datetime` moves only when content changes. These columns are managed. The authored logic must not supply them, and no declared column may collide with their names.

**T9. History.** The previous version of every updated or deleted row must be preserved, with its delete datetime set, and must remain readable by downstream processes. History exists so that a consumer can learn that a row changed or stopped being current. It may be purged after a period, but not before consumers have had a chance to respond.

**T10. Identity.** Where `Identity` is declared, the framework must generate the surrogate, and must not reassign it to another primary key.

### Record

**T11. Log.** Every load attempt must be logged with its outcome (succeeded, succeeded with rejects, failed, aborted, or skipped), its start and end, and any failure message.

**T12. Statistics.** Every completed load must record the rows staged, inserted, updated, deleted and rejected, and the table's resulting row count.

**T13. Catalogue.** The declaration must be recorded in a catalogue that can be queried: description, lineage, keys, column notes, relationships and dependencies, alongside the definition that was installed. Declared relationships are metadata. The framework is not required to create physical constraints or indexes from them.

### Recover

**T14. Safe rerun.** A failed or aborted load must leave the target either unchanged, or in a state from which an ordinary rerun produces the correct result. Rerunning must be a sufficient remedy for a failed load.

**T15. Reload.** On request, the framework must rebuild a table from nothing: reset its state, empty it, and load it again. A reload must affect only the tables selected for it.

**T16. Protected data.** Where `Prohibit rebuild` is declared, a changed definition must not cause existing data to be dropped.

## Conformance tests

Each guarantee can be tested. A conforming framework passes all of these.

| Test | Expected result |
|---|---|
| Load the same snapshot twice. | The second load writes nothing, and no `Row update datetime` changes. |
| Change one non-key value in a snapshot of a million rows. | One update. One previous version in history. |
| Change a column excluded from `Comparison columns`. | No update. |
| Remove a row from a keyed snapshot. | One delete, with its previous version in history and its `Row delete datetime` set. |
| Leave a row out of an incremental return. | The row is unchanged. |
| Return 30% of rows as deletes, against a 5% threshold, on a table above the row threshold. | The load aborts. The target is unchanged. The log says why. |
| Return a row with a null `Not null` column. | The row is rejected with its reason, and does not appear in the target. |
| Return two rows that swap their `Order reference` values. | Both are applied. No uniqueness violation. |
| Supply the same declaration and logic in two supported languages. | The same guarantees, the same managed columns, the same log. |

The reasoning behind each guarantee is in [Load mechanics](/docs/efficient-stable-pipeline/load-mechanics/) and [Fault tolerance](/docs/quality-reliability/fault-tolerance/).
