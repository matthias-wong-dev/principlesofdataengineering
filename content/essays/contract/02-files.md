---
title: Files
nav_title: Files
url: /contract/files/
weight: 2
label: Contract · Sheet 2
lede: The declaration and guarantees for a managed set of files, such as an acquired extract or a landing area.
description: The data engineering contract for files. It defines the declaration header for a managed set of files and the guarantees for staging, reconciliation and change records.
---

A folder is a set of files managed by the framework. The authored logic acquires or writes the files; the framework determines what has changed and records it. A folder is to files what a [table](/contract/tables/) is to rows, with each file's relative path as its key.

## Syntax

```text
Folder ID: qualified_name
Description: text
Lineage: text
[ Notes: text ]

File key: { pattern |
    - pattern
    [ ...n ] }
[ Incremental: { true | false } ]

[ Dependencies: { [] |
    - qualified_name
    [ ...n ] } ]
[ Static: { false | true } ]
[ Prohibit rebuild: { false | true } ]

[ Reject percentage threshold: integer ]
[ Fault tolerance: { continue | block | stop } ]
```

The conventions are those of the [Tables](/contract/tables/#syntax) syntax. A `pattern` is a glob relative to the folder, such as `"sales_*.json"`.

## Example

`CakeV2.SalesExport` holds the daily exports from the CakeV2 orders API, from which [`CakeV2.Sales`](/contract/tables/#examples) is loaded. It receives a few files at a time, so it keeps the default, `Incremental: true`. The framework passes the staging area and the last day loaded successfully.

```python
"""
Folder ID: CakeV2.SalesExport

Description: The sales created or changed in the CakeV2 ordering system each day, as its orders API returns them, kept as received. A sale changed on several days appears in several files; the latest file holds its current state.

Lineage: The CakeV2 orders API, called each morning for the previous day's changes.

File key: "sales_*.json"
"""

import json
from datetime import date, timedelta

import requests

API = "https://cakev2.example.com/api/orders"


def acquire(staging, last_day):
    day = last_day + timedelta(days=1)
    while day < date.today():
        sales = requests.get(API, params={"changed_on": day.isoformat()}).json()
        (staging / f"sales_{day:%Y%m%d}.json").write_text(json.dumps(sales))
        day += timedelta(days=1)
    return staging
```

In this example, the engineer declares which files the folder manages, and writes the Python that calls the API and saves one file per day.

The framework does the rest. It stages the files and reconciles them with the folder. It records which files arrived, changed or were removed, and when. It advances the bookmark only when the load succeeds, so a failed call is made again on the next run.

The engineer writes none of this, and can expect it of any conforming framework.

## Keys

Defaults apply when a key is omitted.

| Key | Required | Default | Meaning |
|---|---|---|---|
| `Folder ID` | Yes | | The folder's identity: a name unique within the project, normally `Schema.Object`. It must agree with the file's name and location. |
| `Description` | Yes | | The business concept the files represent, in business terms, including how they are acquired and how far back they reach. |
| `Lineage` | Yes | | Where the files come from, traced back until it can be followed outside the warehouse. |
| `Notes` | No | | Free text. |
| `File key` | Yes | | One glob pattern, or a list of them, relative to the folder. Together they define which files the framework manages. Patterns may not be absolute or climb out of the folder. |
| `Incremental` | No | `true` | Whether the logic stages only new and changed files (`true`) or a complete snapshot of the managed set (`false`). |
| `Dependencies` | No | Inferred | The objects this folder reads. Inferred from the logic; when declared, the list replaces inference. See [Pipelines](/contract/pipelines/#dependencies). |
| `Static` | No | `false` | Whether the folder loads only once. After a clean load, ordinary runs skip it. |
| `Prohibit rebuild` | No | `false` | Whether existing files are kept when the definition changes. |
| `Reject percentage threshold` | No | `5` | The largest share of staged files a single load may reject, as rejected files over staged files. Above it, the load aborts and the destination is unchanged; at or under it, the accepted files are published. `0` aborts on any reject. The stability waiver does not waive it. Without fault tolerance in the run, any reject aborts the load. |
| `Fault tolerance` | No | From the run | What a failure of this folder, an error or an abort, does to the rest of the run: `continue`, `block` or `stop`, as for a [table](/contract/tables/#fault-tolerance). Undeclared, it follows the run: `continue` with fault tolerance, `stop` without. See [Pipelines](/contract/pipelines/#failure). |

Unlike a table, a folder is incremental by default. A folder that receives a complete snapshot declares `Incremental: false`.

## Remarks

### The header

A folder is declared by a header under the same rules as a [table](/contract/tables/#the-header): one YAML mapping at the start of the file that holds its logic. Only the header is part of the contract. The logic that acquires the files is written after the header, in Python or the platform's own language, and its exact form is set by the framework.

### What the logic returns

The authored logic writes files into a staging area the framework provides for that load, then returns it.

| Declaration | The logic returns | Managed files not staged |
|---|---|---|
| `Incremental: false` | The staging area, holding the complete managed set. | Deleted. |
| `Incremental: true` | The staging area, holding new and changed files, and optionally a list of files to delete; or nothing, when there is no work. | Kept. |

Files to delete are named by exact relative path. Each must match the `File key`, and none may also be staged.

## Guarantees

### Stage

**F1. Staging.** The framework must issue a staging area for each load, empty before the logic runs. The destination must not change until staging is complete and checked.

**F2. Ownership.** The framework manages exactly the files matching `File key`. It must not modify or delete files outside the patterns. A staged file that matches no pattern must be rejected, not published.

### Check

**F3. Genuine change.** For each staged file, the framework must determine whether it is an *insert* (a new path), an *update* (an existing path whose content differs), or *unchanged*. Unchanged files must not be rewritten.

**F4. Deletes.** For a snapshot folder, managed files absent from staging are deletes. For an incremental folder, only the files explicitly named for deletion are deletes.

**F5. Rejection.** Rejected files must be kept apart from the destination, with the reason for rejection, and must never be published. `Reject percentage threshold` decides whether the load aborts: if the rejected files are more than that share of the staged files, the load must abort and leave the destination unchanged; otherwise the accepted files are published. Without fault tolerance in the run, any rejection must abort the load. An abort then follows the folder's `Fault tolerance` (see [Pipelines](/contract/pipelines/#failure)).

### Apply and record

**F6. Change record.** Every successful change must be recorded: which paths were inserted, updated and deleted, and when. For every managed file, the framework must know when it was first acquired and when its content last genuinely changed. These are the file equivalents of `Row insert datetime` and `Row update datetime`. The record is managed: the authored logic cannot write or delete it.

**F7. Reading changes.** A consumer must be able to ask which files were inserted or updated after a given datetime, and which were deleted after it. This is how a [table](/contract/tables/) reads a folder incrementally, using its own [bookmark](/contract/pipelines/#the-bookmark).

**F8. Log and statistics.** Every load attempt must be logged with its outcome and any failure message. Every completed load must record the files staged, inserted, updated, deleted and rejected.

**F9. Catalogue.** The declaration must be recorded in the same queryable catalogue as tables.

### Recover

**F10. Safe rerun.** A failed load must leave the destination unchanged, or in a state from which an ordinary rerun produces the correct result. Its staging area should be kept for inspection until the next load.

## Conformance tests

A conforming framework produces the following results.

| Test | Expected result |
|---|---|
| Stage the same files twice. | The second load records no inserts or updates. |
| Stage a file with the same name and different content. | One update, with a new change datetime. |
| Leave a file out of an incremental load. | The file is kept. |
| Leave a file out of a snapshot load. | The file is deleted, and the deletion is in the change record. |
| Stage a file that matches no `File key` pattern. | The file is rejected and not published. |
| Stage 20 files, one rejected, under the default reject threshold, in a fault-tolerant run. | The other 19 are published. |
| Stage 10 files, one rejected, under the default reject threshold. | The load aborts. The destination is unchanged, and the rejected file is kept with its reason. |
| Place an unrelated file beside the managed set. | No load touches it. |
| Ask for files changed since a datetime. | Exactly the files inserted or updated after it. |

## Implementations

This sheet is implemented by [Weaver](https://weaverstack.dev/), for Microsoft Fabric: [Folder documents](https://docs.weaverstack.dev/reference/weaver-documents/folder/).

## See also

**Other sheets:** [Tables](/contract/tables/), [Pipelines](/contract/pipelines/), [Tests and assumptions](/contract/tests/).

**In the book:** [Acquiring information](/docs/efficient-stable-pipeline/acquiring-information/).
