---
title: Tables
nav_title: Tables
url: /contract/tables/
weight: 1
label: Contract · Sheet 1
lede: The declaration and guarantees for a table in any language.
description: The data engineering contract for tables. It defines the declaration header and the guarantees a conforming framework provides once a table's keys are declared.
---

A table is a set of rows produced by authored logic: a query, a function or a program, in any language. The logic returns the rows the table should receive. The framework is responsible for everything between those rows and the published table.

## Syntax

```text
Table ID: qualified_name
Description: text
Lineage: text
[ Notes: text ]

[ Schema:
    column_name: data_type
    [ ...n ] ]
[ Column notes:
    column_name: text
    [ ...n ] ]

[ Primary key: column_list ]
[ Unique keys:
    - column_list
    [ ...n ] ]
[ Not null:
    - column_name
    [ ...n ] ]
[ Identity: column_name ]
[ Foreign keys:
    - column_list: qualified_name[column_list]
    [ ...n ] ]

[ Dependencies: { [] | 
    - qualified_name
    [ ...n ] } ]

[ Incremental: { false | true } ]
[ { Comparison columns: column_list
  | Comparison exclusions: column_list } ]
[ History: { discard | retain | archive } ]

[ Delete percentage threshold: integer ]
[ Update percentage threshold: integer ]
[ Stability row threshold: integer ]
[ Reject percentage threshold: integer ]
[ Fault tolerance: { continue | block | stop } ]

[ Static: { false | true } ]
[ Prohibit rebuild: { false | true } ]

qualified_name ::= a name unique within the project, normally Schema.Object
column_list ::= column_name [ , ...n ]
```

| Convention | Meaning |
|---|---|
| `[ ]` | Optional. |
| `{ a \| b }` | One of the choices. |
| `[ ...n ]` | The preceding item may repeat. |
| `::=` | Defines a placeholder used above. |

In `Foreign keys`, the brackets around the parent columns, written without spaces, are literal. In `Dependencies`, `[]` is a literal empty list.

## Examples

`Cake.Sales` combines the sales of two ordering systems. Its logic is a SQL query, so its schema and dependencies are inferred from the query. A sale whose status has no mapping comes back with no `Status ID`, and is rejected under `Not null`.

```sql
/*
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
*/

select v1.[Sales ID]
     , 'CakeV1'          as [Source system]
     , v1.[Sales date]
     , sm.[Status ID]
     , dc.[Campaign ID]
     , v1.[Sales value]
  from CakeV1.Sales v1
  left join Cake.StatusMap sm
    on sm.[Source system] = 'CakeV1'
   and sm.[Status code] = v1.[Status code]
 cross join (select [Campaign ID]
               from Cake.RefCampaign
              where [Is default] = 1) dc

union all

select v2.[Sales ID]
     , 'CakeV2'
     , v2.[Sales date]
     , sm.[Status ID]
     , cm.[Campaign ID]
     , v2.[Sales value]
  from CakeV2.Sales v2
  left join Cake.StatusMap sm
    on sm.[Source system] = 'CakeV2'
   and sm.[Status code] = v2.[Status code]
  left join Cake.CampaignMap cm
    on cm.[Source system] = 'CakeV2'
   and cm.[Campaign code] = v2.[Campaign code]
```

`CakeV2.Sales` is loaded by Python, whose result the framework cannot infer, so it declares its schema. It receives only the sales that changed, so it is incremental. The framework passes the export files that arrived since the last successful load; how it passes them is the framework's choice.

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

import pandas as pd


def read(new_files):
    sales = pd.concat(pd.read_json(f) for f in new_files)
    latest = sales.sort_values("changed_at").drop_duplicates("id", keep="last")
    return latest.rename(columns={
        "id": "Sales ID",
        "date": "Sales date",
        "status": "Status code",
        "campaign": "Campaign code",
        "value": "Sales value",
    })[["Sales ID", "Sales date", "Status code", "Campaign code", "Sales value"]]
```

In these examples, the engineer declares what each table is: what it represents, its keys, the columns that must have a value, and whether it keeps history. The logic is an ordinary SQL query or Python function that returns the rows.

Whatever the language, the framework does the rest. It stages the rows and checks the keys. It rejects the sales that break them and keeps each with the reason. It compares the remaining rows with the table, and applies the inserts, updates and deletes. It records when each row was inserted, updated and deleted, keeps prior versions where history is declared, and logs the load. For `CakeV2.Sales`, it also keeps the bookmark, so the next load reads only the files that have arrived since.

The engineer writes none of this, and can expect it of any conforming framework.

## Keys

Defaults apply when a key is omitted.

### Name and description

| Key | Required | Meaning |
|---|---|---|
| `Table ID` | Yes | The table's identity: a name unique within the project, normally `Schema.Object`. It must agree with the file's name and location. |
| `Description` | Yes | The business concept the table represents, in business terms: what it is, how it is derived, and when it is unsafe to rely on. It does not restate the row grain, which the primary key carries. Placeholder values such as `tbd` and `n/a` are not accepted. |
| `Lineage` | Yes | Where the data comes from, traced back until it can be followed outside the warehouse: to the system, process or organisation it was acquired from. Within the warehouse, it names the objects the data came from, so the trail can be followed upstream. It does not create a dependency. |
| `Notes` | No | Free text for anything a reader should know. |

### Shape

| Key | Required | Meaning |
|---|---|---|
| `Schema` | No, if inferable | An ordered mapping of column name to type. Inferred from the logic where the framework can do so, as with a SQL query. Declared where it cannot, as with Python. A declared schema is authoritative. |
| `Column notes` | No | A note for each column that needs one, keyed by exact column name. |

### Assertions

Assertions state what must be true of every row. The framework checks them on every load.

| Key | Asserts | Meaning |
|---|---|---|
| `Primary key` | Uniqueness and existence | The ordered set of columns that identifies a row. No two current rows may share it, and none of its columns may be null. |
| `Unique keys` | Uniqueness | Further column sets that must each be unique among current rows. None may repeat the primary key. |
| `Not null` | Existence | Columns that must have a value. Primary-key columns are already not null and are not repeated here. |

### Identity

| Key | Default | Meaning |
|---|---|---|
| `Identity` | None | The name of a surrogate key column, such as `Sales SK`, generated by the framework. It identifies a row of this table with a single, compact number that other tables can join on. Under `History: retain`, each version is a row and has its own identity. It sits outside `Schema`, and is never the primary key: the primary key identifies the business entity, and a later load must match rows by the key the source supplies. See [Entity tracking](/docs/creating-information/entity-tracking/). |

### Relationships

| Key | Meaning |
|---|---|
| `Foreign keys` | Relationships to other tables, as `child columns: Target[parent columns]`. Foreign keys are logical. They are recorded in the catalogue, are not enforced on load, create no physical constraint and do not create a dependency. |

### Dependencies

| Key | Default | Meaning |
|---|---|---|
| `Dependencies` | Inferred | The objects this table reads. Inferred from the logic where the framework can inspect it: relation references in SQL, imports in Python. When declared, the list replaces inference. `Dependencies: []` declares that there are none. See [Pipelines](/contract/pipelines/#dependencies). |

### Change

| Key | Default | Meaning |
|---|---|---|
| `Incremental` | `false` | Whether keys absent from the logic's return are deleted. With `false`, the logic returns the whole table, and a key it no longer returns is deleted. With `true`, a key the logic does not return is kept; only explicit delete keys remove rows. Requires a primary key. |
| `Comparison columns` | Every non-key column | The columns compared to decide whether a matched row has genuinely changed. Requires a primary key, and may not include key columns. |
| `Comparison exclusions` | None | Columns left out of the comparison, such as a source's own update timestamp; every other non-key column is compared. An alternative to `Comparison columns`: a table declares one or neither, not both. Requires a primary key. |
| `History` | `discard` | What happens to the previous version of a row when it is updated or deleted: `discard`, `retain` or `archive`. See [History](#history). `retain` and `archive` require a primary key. |

### Fault tolerance

A fault is anything that keeps a load from publishing all it staged: an error, a stability breach, or rejected rows. The thresholds decide whether this table publishes: the delete and update thresholds ([T5](#check)) and the reject threshold ([T6](#check)). `Fault tolerance` decides what a failure of the table does to the rest of the run ([P7](/contract/pipelines/#failure)).

| Key | Default | Meaning |
|---|---|---|
| `Delete percentage threshold` | `5` | The largest share of existing rows a single load may delete. `100` disables the check. |
| `Update percentage threshold` | `20` | The largest share of existing rows a single load may update. `100` disables the check. |
| `Stability row threshold` | `1000000` | The table size at which the delete and update checks begin to apply. |
| `Reject percentage threshold` | `5` | The largest share of staged rows a single load may reject, as rejected rows over staged rows. Above it, the load aborts and the target is unchanged; at or under it, the accepted rows are published. `0` aborts on any reject. It applies to tables of any size, and the stability waiver does not waive it. Without fault tolerance in the run, any reject aborts the load. Declared `0` where the table must never be published with rows missing. |
| `Fault tolerance` | From the run | What a failure of this table, an error or an abort from any threshold, does to the rest of the run. With `continue`, its dependants run on its last published state, and everything else continues. With `block`, the whole chain beneath it is pruned from the run, and independent branches continue. With `stop`, no new work starts anywhere in the run. Undeclared, it follows the run: `continue` with fault tolerance, `stop` without. See [Pipelines](/contract/pipelines/#failure). |

### Lifecycle

| Key | Default | Meaning |
|---|---|---|
| `Static` | `false` | Whether the table loads only once. After a clean load, ordinary runs skip it until it is reloaded or rebuilt. |
| `Prohibit rebuild` | `false` | Whether existing data is kept when the definition changes, rather than dropped and recreated. |

## Remarks

### The header

A table is declared by a header: a YAML mapping at the start of the file that holds its logic. In SQL, the header is the opening block comment. In Python, it is the module docstring. Other languages use their equivalent.

Only the header is part of the contract. The contract specifies what the logic returns. How it is written is up to the engineer.

- Keys are case-sensitive. An unknown or repeated key is an error.
- A key whose value the framework can infer from the logic, such as the columns a query returns or the objects it reads, may be omitted. A declared value replaces the inferred one.
- The meaning of the header does not depend on the language of the logic.
- A framework may accept further keys for its own platform. It must not change the meaning of the keys above.

### The logic

Every table has logic, written after the header in the table's own language. In SQL, it is a query. In Python, it is a function that returns the rows; its exact form is set by the framework. The logic produces the rows and nothing else. Staging, comparison, rejection, change datetimes and logging are the framework's.

### What the logic returns

The logic returns business columns only, never the columns the framework manages. What the returned rows mean depends on the declaration.

| Declaration | The logic returns | A key that is not returned |
|---|---|---|
| Primary key | The whole table. | Deleted. |
| Primary key, `Incremental: true` | Candidate inserts and updates, and optionally the keys of rows to delete; or nothing, when there is no work. | Kept. |
| No primary key | The whole table. | Not applicable. |

### History

`History` determines what happens to the previous version of a row when it is updated or deleted.

| Value | The table holds | Previous versions | Comparable to |
|---|---|---|---|
| `discard` | Current rows. | Not kept. | An ordinary table. |
| `retain` | Every version of every row. | Kept in the table, each closed with the datetime it was superseded or deleted. | A type 2 slowly changing dimension. |
| `archive` | Current rows. | Moved to a separate history table, with the period each version was current. | A SQL Server system-versioned temporal table. |

Each version is current from its `Row update datetime` to its `Row delete datetime` ([T8](#apply)). Under `retain`, the primary key is unique among current rows rather than across the table. Under `archive`, the current table is the same as under `discard`, and the history table can be queried for the state at any moment.

`discard` and `retain` are required of every conforming framework. `archive` is optional: a framework that does not support it must treat `History: archive` as an error, not fall back to another setting.

Under every setting, a delete remains visible to downstream tables until they have had the chance to respond (see [Pipelines](/contract/pipelines/)).

### Tables without a primary key

Without a primary key, the framework cannot match a returned row to an existing one, so it cannot tell inserts, updates and deletes apart. A table without a primary key is permitted, with these consequences:

| Applies | Does not apply |
|---|---|
| Staging and shape (T1, T2) | Genuine change and deletes (T3, T4) |
| `Not null` and `Unique keys` (T6) | Stability thresholds (T5) |
| Logging and statistics (T11, T12) | `History` other than `discard` (T9) |
| Catalogue, rerun and reload (T13 to T15) | `Incremental`, `Comparison columns` and `Comparison exclusions`, which are errors |

The target is replaced wholesale on each load, and every row carries the datetime of the load that wrote it. Consumers cannot read the table incrementally.

## Guarantees

A conforming framework provides every guarantee below for every keyed table, in every language it supports.

### Stage

**T1. Staging.** The framework must stage the returned rows before modifying the target. The target must not change until the checks below are complete.

**T2. Shape.** Staged rows must contain every column in the schema, declared or inferred, and no other. The framework must not silently coerce, rename, or drop columns to make them fit.

### Check

**T3. Genuine change.** The framework must classify each staged row by its primary key: an *insert* when the key is new, an *update* when the key exists and a comparison column differs, and *unchanged* otherwise. Unchanged rows must not be written. Loading the same input twice therefore changes nothing the second time.

**T4. Deletes.** Unless the table is incremental, target rows whose keys are absent from staging are deletes. For an incremental table, only the explicitly returned delete keys are deletes. The framework must not delete on absence when `Incremental: true`.

**T5. Stability.** Before writing to a table holding at least `Stability row threshold` rows, the framework must compute the proposed updates and deletes as shares of the existing rows. If either exceeds its threshold, the load must abort, leaving the target unchanged, whether or not the run is fault tolerant. The framework may allow a single invocation to waive these thresholds explicitly. A waiver must be recorded, and must not persist beyond that invocation.

**T6. Assertions.** The framework must reject rows that break the declared assertions:

- **Existence:** a null in a primary-key or `Not null` column.
- **Uniqueness:** two staged rows with the same primary key, or the same value in a unique key; or a unique-key value that would be repeated in the target once the load is applied.

The last check is against the final state of the target. A row keeping its own value is not a violation, and neither is a row taking a value another row gives up in the same load. Foreign keys are not checked.

Rejected rows must be kept with the reason for rejection, and must never reach the target. `Reject percentage threshold` decides whether the load aborts: if the rejected rows are more than that share of the staged rows, the load must abort and leave the target unchanged; otherwise the accepted rows are published. Without fault tolerance in the run, any rejection must abort the load. Either way, the outcome must record that rows were rejected, and an abort then follows the table's `Fault tolerance` (see [Pipelines](/contract/pipelines/#failure)).

### Apply

**T7. Controlled apply.** The framework must apply only the checked deletes, updates and inserts.

**T8. Change datetimes.** The framework must maintain three columns on every row:

| Column | Meaning |
|---|---|
| `Row insert datetime` | When the row, by its primary key, first entered the table. |
| `Row update datetime` | When this version of the row began: the row's insert, or its last genuine change. |
| `Row delete datetime` | When this version stopped being current. Current rows carry a far-future value such as `9999-12-31`. |

Because unchanged rows are never written, `Row update datetime` moves only when content changes. These columns are managed. The authored logic must not supply them, and no declared column may collide with their names.

**T9. History.** The framework must treat previous versions as `History` declares: discard them, retain them in the table, or, where it supports `archive`, archive them to a history table. A framework that does not support `archive` must treat its declaration as an error. Under every setting, a deleted key must remain visible to consumers, with its delete datetime, until they can respond.

**T10. Identity.** Where `Identity` is declared, the framework must assign a new identity to every row it inserts, including every new version under `retain`. An update in place must keep the row's identity. An identity must never be reused.

### Record

**T11. Log.** Every load attempt must be logged with its outcome (succeeded, succeeded with rejects, failed, aborted, or skipped), its start and end, and any failure message.

**T12. Statistics.** Every completed load must record the rows staged, inserted, updated, deleted and rejected.

**T13. Catalogue.** The declaration must be recorded in a catalogue that can be queried: description, lineage, schema, assertions, relationships and dependencies, whether declared or inferred, alongside the definition that was installed.

### Recover

**T14. Safe rerun.** A failed or aborted load must leave the target either unchanged, or in a state from which an ordinary rerun produces the correct result. Rerunning must be a sufficient remedy for a failed load.

**T15. Reload.** On request, the framework must rebuild a table from nothing: reset its state, empty it, and load it again. A reload must affect only the tables selected for it.

**T16. Protected data.** Where `Prohibit rebuild` is declared, a changed definition must not cause existing data to be dropped.

## Conformance tests

A conforming framework produces the following results.

| Test | Expected result |
|---|---|
| Load the same snapshot twice. | The second load writes nothing, and no `Row update datetime` changes. |
| Change one non-key value in a snapshot of a million rows. | One update. |
| Change a column left out by `Comparison columns` or named in `Comparison exclusions`. | No update. |
| Remove a row from the return of a table that is not incremental. | One delete, with its delete datetime visible to consumers. |
| Leave a row out of the return of an incremental table. | The row is unchanged. |
| Return 30% of rows as deletes, against a 5% threshold, on a table above the row threshold. | The load aborts. The target is unchanged. The log says why. |
| Stage 20 rows, one with a null `Not null` column, under the default reject threshold, in a fault-tolerant run. | The row is rejected with its reason, and does not appear in the target. The other 19 are published. |
| Stage 10 rows, one with a null `Not null` column, under the default reject threshold, in a fault-tolerant run. | The load aborts, because 10% exceeds 5%. The target is unchanged, and the rejected row is kept with its reason. |
| Return a row with a null `Not null` column, in a run without fault tolerance. | The load aborts. The target is unchanged, and the rejected row is kept with its reason. |
| Return two rows with the same primary key. | They are rejected. The target never holds two current rows with that key. |
| Return one row with a null `Not null` column to a table declaring `Reject percentage threshold: 0`, in a fault-tolerant run. | The load aborts. The target is unchanged, and the rejected row is kept with its reason. |
| Waive the stability thresholds for a run in which a load rejects more than its reject threshold. | The load still aborts. |
| Return two rows that swap their values in a unique key. | Both are applied. No uniqueness violation. |
| Update a row with `Identity` and `History: discard` or, where supported, `archive`. | Its identity is unchanged. |
| Update a row with `Identity` and `History: retain`. | The new version has a new identity; the earlier version keeps its own. Both carry the same primary key. |
| Delete a row, then insert a new primary key. | The new row receives a new identity, never the deleted row's. |
| Update a row with `History: retain`. | Two rows for the key. The earlier one's `Row delete datetime` equals the later one's `Row update datetime`. |
| Update a row with `History: archive`, where `archive` is supported. | One row for the key in the table; its previous version in the history table. |
| Declare `History: archive` where `archive` is not supported. | An error; nothing is loaded. |
| Load a table without a primary key twice, with different rows. | The target holds exactly the second set of rows. |
| Omit `Schema` and `Dependencies` from a SQL table. | Both are inferred and recorded in the catalogue. |
| Supply the same declaration and logic in two supported languages. | The same guarantees, the same managed columns, the same log. |

## Implementations

This sheet is implemented by [Weaver](https://weaverstack.dev/), for Microsoft Fabric: [Table documents](https://docs.weaverstack.dev/reference/weaver-documents/table/). Weaver currently implements `History: discard`; `retain` and `archive` are planned.

## See also

**Other sheets:** [Files](/contract/files/), [Pipelines](/contract/pipelines/), [Tests and assumptions](/contract/tests/).

**In the book:** [Load mechanics](/docs/efficient-stable-pipeline/load-mechanics/), [Fault tolerance](/docs/quality-reliability/fault-tolerance/), [Entity tracking](/docs/creating-information/entity-tracking/).
