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
Table ID: Cake.Sales

Description: Cakes sold to customers through either ordering system, with each system's statuses and campaigns conformed to the shared references. A sale is recorded when it is ordered; whether it was paid, collected or refunded is its status. Sales value is in dollars, including GST.

Lineage: CakeV1.Sales and CakeV2.Sales, combined, with each system's status codes mapped through Cake.StatusMap and campaign codes through Cake.CampaignMap.

Primary key: Sales ID, Source system

Identity: Sales SK

Not null:
  - Sales date
  - Status ID
  - Sales value

Foreign keys:
  - Status ID: Cake.RefStatus[Status ID]
  - Campaign ID: Cake.RefCampaign[Campaign ID]
  - Sales date: Cake.RefCalendar[Date]

Column notes:
  Sales ID: The sale's number in its own system. The two systems number independently, so the same number can appear in both.
  Campaign ID: The campaign the sale was made under. CakeV1 records no campaign, so its sales carry the default campaign.

Delete percentage threshold: 1

Notes: Neither system deletes a sale; a cancellation is a change of status. A large delete therefore means a broken extract, and is held for review.

History: archive
```

In SQL, the header is the opening block comment. In Python, it is the module docstring.

```sql
/*
Table ID: Cake.Sales
Description: Cakes sold to customers through either ordering system, with statuses and campaigns conformed to the shared references.
Lineage: CakeV1.Sales and CakeV2.Sales, combined, with codes mapped through Cake.StatusMap and Cake.CampaignMap.
Primary key: Sales ID, Source system
*/
select v1.[Sales ID], 'CakeV1' as [Source system], v1.[Sales date],
       sm.[Status ID], -1 as [Campaign ID], v1.[Sales value]
from CakeV1.Sales v1
join Cake.StatusMap sm on sm.[System] = 'CakeV1' and sm.[Source status code] = v1.[Status code]
union all
select v2.[Sales ID], 'CakeV2', v2.[Sales date],
       sm.[Status ID], cm.[Campaign ID], v2.[Sales value]
from CakeV2.Sales v2
join Cake.StatusMap sm on sm.[System] = 'CakeV2' and sm.[Source status code] = v2.[Status code]
join Cake.CampaignMap cm on cm.[System] = 'CakeV2' and cm.[Source campaign code] = v2.[Campaign code];
```

```python
"""
Table ID: CakeV2.Sales
Description: Sales recorded in the CakeV2 ordering system, with CakeV2's own status and campaign codes. A sale changed on several days takes its latest state.
Lineage: CakeV2.SalesExport, the daily exports from the CakeV2 orders API.
Primary key: Sales ID
Incremental: true
Schema:
  Sales ID: int
  Sales date: date
  Status code: string
  Campaign code: string
  Sales value: decimal(10,2)
"""

class CakeV2__Sales(Table):
    def read(self):
        return latest_state(Files.CakeV2__SalesExport)
```

The SQL table declares no schema and no dependencies, because both can be read from the query. The Python table declares its schema, because a framework cannot know what a program will return until it runs.

## Keys

Keys are case-sensitive. An unknown or repeated key is an error, not a warning.

**Whatever can be inferred is optional.** Where the framework can work something out from the logic itself, such as the columns a query returns or the tables it reads, the key may be omitted. When it is declared, the declaration replaces the inference.

### Identity and description

| Key | Required | Meaning |
|---|---|---|
| `Table ID` | Yes | The table's identity, as `Schema.Object`. It must agree with the file's name and location. |
| `Description` | Yes | The business concept this object represents, in business terms: what it is, how it is derived, and when it is unsafe to rely on. Not the row grain, which the primary key already carries. Placeholders such as `tbd` or `n/a` are not a description. |
| `Lineage` | Yes | Where the data comes from, traced back until it can be followed outside the warehouse: to the system, process or organisation it was acquired from. Within the warehouse, it names the objects the data came from, so the trail can be followed upstream. Lineage describes origin; it does not create a dependency. |
| `Notes` | No | Free text for anything a reader should know. |
| `Revision notes` | No | A list of dated notes recording how the definition has changed. |

### Shape

| Key | Required | Meaning |
|---|---|---|
| `Schema` | No, if inferable | An ordered mapping of column name to type. Inferred from the logic where the framework can do so, as with a SQL query. Declared where it cannot, as with Python. When declared, it is authoritative. |
| `Column notes` | No | A note for each column that needs one, keyed by exact column name. |

### Assertions

The assertions say what must be true of every row. The framework checks them on every load, so they are enforced, not merely documented.

| Key | Asserts | Meaning |
|---|---|---|
| `Primary key` | Uniqueness and existence | The ordered set of columns that identifies a row. No two current rows may share it, and none of its columns may be null. |
| `Unique keys` | Uniqueness | Further column sets that must each be unique among current rows. None may repeat the primary key. |
| `Not null` | Existence | Columns that must have a value. Primary-key columns are already not null and are not repeated here. |

### Relationships

| Key | Meaning |
|---|---|
| `Foreign keys` | Relationships to other tables, as `child columns: Target[parent columns]`. Foreign keys are **logical**. They are recorded in the catalogue for readers, models and tools. They are not enforced on load, create no physical constraint, and do not create a dependency. |

### Dependencies

| Key | Default | Meaning |
|---|---|---|
| `Dependencies` | Inferred | The objects this table reads. Inferred from the logic: relation references in SQL, imports in Python. When declared, the list replaces inference. `Dependencies: []` declares that there are none. See [Pipelines](/contract/pipelines/#dependencies). |

### Change

| Key | Default | Meaning |
|---|---|---|
| `Incremental` | `false` | **Do not auto-delete.** With `false`, the logic returns the whole table, and a key it no longer returns is deleted. With `true`, a key the logic does not return is left alone; only an explicit delete deletes. Requires a primary key. |
| `Comparison columns` | Every non-key column | The columns compared to decide whether a matched row has genuinely changed. Requires a primary key, and may not include key columns. |
| `History` | `discard` | What happens to the previous version of a row when it is updated or deleted: `discard`, `retain` or `archive`. See [History](#history). `retain` and `archive` require a primary key. |
| `Identity` | None | The name of a framework-generated surrogate column. It sits outside `Schema`, and cannot be the primary key, because a later load must be able to match a row from the source. |

### Stability

| Key | Default | Meaning |
|---|---|---|
| `Delete percentage threshold` | `5` | The largest share of existing rows a single load may delete. `100` disables the check. |
| `Update percentage threshold` | `20` | The largest share of existing rows a single load may update. `100` disables the check. |
| `Stability row threshold` | `1000000` | The table size at which the percentage checks begin to apply. |

### Lifecycle

| Key | Default | Meaning |
|---|---|---|
| `Static` | `false` | Load once. After a clean load, ordinary runs skip the table until it is reloaded or rebuilt. |
| `Prohibit rebuild` | `false` | When the definition changes, keep the existing data rather than dropping and recreating it. |

A framework may accept further keys for its own platform. It must not change the meaning of these.

## What the logic returns

The authored logic returns rows. What those rows mean depends on the declaration.

| Declaration | The logic returns | A key not returned |
|---|---|---|
| Primary key | The whole table. | Deleted. |
| Primary key, `Incremental: true` | Candidate inserts and updates, and optionally the keys of rows to delete. Or nothing, when there is no work. | Left alone. Only an explicit delete deletes. |
| No primary key | The whole table. | Not applicable. See [Tables without a primary key](#tables-without-a-primary-key). |

The returned rows carry business columns only. They must not carry the columns the framework manages.

## History

When a row is updated or deleted, its previous version either goes or stays. `History` declares which.

| Value | The table holds | Previous versions | Comparable to |
|---|---|---|---|
| `discard` | Current rows. | Not kept. | An ordinary table. |
| `retain` | Every version of every row, in the same table. | Kept as rows, each closed with the datetime it was superseded or deleted. | A type 2 slowly changing dimension. |
| `archive` | Current rows. | Moved to a separate history table, with the same columns and the period each version was current. | A SQL Server system-versioned temporal table. |

The change datetimes ([T8](#apply)) give every version its period: from `Row update datetime` to `Row delete datetime`. With `retain`, the primary key is unique among current rows, those with the far-future delete datetime, rather than across the whole table. With `archive`, the current table stays exactly as it would be under `discard`, and the history table can be queried for the state as at any moment.

Under every setting, a delete must remain visible to downstream tables until they have had the chance to respond (see [Pipelines](/contract/pipelines/)). `discard` discards old versions. It does not hide the fact of a change.

## Tables without a primary key

A primary key is what lets the framework tell one row from another. Without one, it cannot say which row was updated, which was deleted, or whether anything changed at all. So a table without a primary key is allowed, but it opts out of most of the contract.

The framework must still:

- stage the rows before touching the target, and check their shape (T1, T2);
- check `Not null` and `Unique keys` (T6);
- replace the target **wholesale** with the returned rows, as one change;
- log the load and record the rows staged and the resulting row count (T11, T12);
- record the declaration (T13), and support rerun and reload (T14, T15).

It cannot, and so need not:

- detect genuine change, or tell inserts, updates and deletes apart (T3, T4);
- apply stability thresholds, which are shares of updated and deleted rows (T5);
- keep row history; `History` must be `discard` (T9);
- load incrementally; `Incremental: true` and `Comparison columns` are errors.

Every row gets the datetime of the load that wrote it. A consumer cannot read such a table incrementally: every load looks like the whole table changed.

This is the price of not saying what a row is. Declare the key, and the rest of the contract follows.

## Guarantees

A conforming framework must provide every guarantee below, for every keyed table, in every language it supports.

### Stage

**T1. Staging.** The framework must stage the returned rows before modifying the target. The target must not change until the checks below are complete.

**T2. Shape.** Staged rows must contain every column in the schema, declared or inferred, and no other. The framework must not silently coerce, rename, or drop columns to make them fit.

### Check

**T3. Genuine change.** The framework must classify each staged row by its primary key: an *insert* when the key is new, an *update* when the key exists and a comparison column differs, and *unchanged* otherwise. Unchanged rows must not be written. It follows that loading the same input twice changes nothing the second time.

**T4. Deletes.** Unless the table is incremental, target rows whose keys are absent from staging are deletes. For an incremental table, only the explicitly returned delete keys are deletes. The framework must not delete on absence when `Incremental: true`.

**T5. Stability.** Before writing to a table holding at least `Stability row threshold` rows, the framework must compute the proposed updates and deletes as shares of the existing rows. If either exceeds its threshold, the load must abort, leaving the target unchanged. The framework may allow a single invocation to waive these thresholds explicitly. A waiver must be recorded, and must not persist beyond that invocation.

**T6. Assertions.** The framework must reject rows that break the declared assertions:

- **Existence:** a null in a primary-key or `Not null` column.
- **Uniqueness:** two staged rows with the same primary key, or the same value in a unique key; or a unique-key value that would be repeated in the target once the load is applied.

The last check is against the *final* state. A row keeping its own value is not a violation, and neither is a row taking a value another row is giving up in the same load. Foreign keys are logical and are not checked here.

Rejected rows must be kept with the reason for rejection, and must never reach the target. Whether a rejection fails the load or lets the safe rows proceed is the pipeline's fault-tolerance policy (see [Pipelines](/contract/pipelines/)). Either way, the outcome must record that rows were rejected.

### Apply

**T7. Controlled apply.** The framework must apply only the checked deletes, updates and inserts.

**T8. Change datetimes.** The framework must maintain three columns on every row:

| Column | Meaning |
|---|---|
| `Row insert datetime` | When the row, by its primary key, first entered the table. |
| `Row update datetime` | When this version of the row began: the row's insert, or its last genuine change. |
| `Row delete datetime` | When this version stopped being current. Current rows carry a far-future value such as `9999-12-31`. |

Because unchanged rows are never written, `Row update datetime` moves only when content changes. These columns are managed. The authored logic must not supply them, and no declared column may collide with their names.

**T9. History.** The framework must treat previous versions as `History` declares: discard them, retain them in the table, or archive them to a history table. Under every setting, a deleted key must remain visible to consumers, with its delete datetime, until they can respond.

**T10. Identity.** Where `Identity` is declared, the framework must generate the surrogate, and must not reassign it to another primary key.

### Record

**T11. Log.** Every load attempt must be logged with its outcome (succeeded, succeeded with rejects, failed, aborted, or skipped), its start and end, and any failure message.

**T12. Statistics.** Every completed load must record the rows staged, inserted, updated, deleted and rejected, and the table's resulting row count.

**T13. Catalogue.** The declaration must be recorded in a catalogue that can be queried: description, lineage, schema, assertions, relationships and dependencies, whether declared or inferred, alongside the definition that was installed.

### Recover

**T14. Safe rerun.** A failed or aborted load must leave the target either unchanged, or in a state from which an ordinary rerun produces the correct result. Rerunning must be a sufficient remedy for a failed load.

**T15. Reload.** On request, the framework must rebuild a table from nothing: reset its state, empty it, and load it again. A reload must affect only the tables selected for it.

**T16. Protected data.** Where `Prohibit rebuild` is declared, a changed definition must not cause existing data to be dropped.

## Conformance tests

Each guarantee can be tested. A conforming framework passes all of these.

| Test | Expected result |
|---|---|
| Load the same snapshot twice. | The second load writes nothing, and no `Row update datetime` changes. |
| Change one non-key value in a snapshot of a million rows. | One update. |
| Change a column excluded from `Comparison columns`. | No update. |
| Remove a row from the return of a table that is not incremental. | One delete, with its delete datetime visible to consumers. |
| Leave a row out of the return of an incremental table. | The row is unchanged. |
| Return 30% of rows as deletes, against a 5% threshold, on a table above the row threshold. | The load aborts. The target is unchanged. The log says why. |
| Return a row with a null `Not null` column. | The row is rejected with its reason, and does not appear in the target. |
| Return two rows with the same primary key. | They are rejected. The target never holds two current rows with that key. |
| Return two rows that swap their values in a unique key. | Both are applied. No uniqueness violation. |
| Update a row with `History: retain`. | Two rows for the key. The earlier one's `Row delete datetime` equals the later one's `Row update datetime`. |
| Update a row with `History: archive`. | One row for the key in the table; its previous version in the history table. |
| Load a table without a primary key twice, with different rows. | The target holds exactly the second set of rows. |
| Omit `Schema` and `Dependencies` from a SQL table. | Both are inferred and recorded in the catalogue. |
| Supply the same declaration and logic in two supported languages. | The same guarantees, the same managed columns, the same log. |

The reasoning behind each guarantee is in [Load mechanics](/docs/efficient-stable-pipeline/load-mechanics/) and [Fault tolerance](/docs/quality-reliability/fault-tolerance/).
