---
title: Files
nav_title: Files
url: /contract/files/
weight: 2
label: Contract · Sheet 2
lede: The declaration and guarantees for a managed set of files, such as an acquired extract or a landing area.
description: The data engineering contract for files. The declaration header for a managed set of files, and what a conforming framework must guarantee about staging, reconciliation and change records.
---

## Scope

Not all data arrives as rows. Extracts, exports, documents and API responses arrive as files, and the files are often the first place the data is held. A *folder* is a set of files that the framework manages: the authored logic acquires or writes the files, and the framework decides what has changed and keeps a record of it.

A folder plays the part for files that a [table](/contract/tables/) plays for rows. Its key is the file's relative path.

## Declaration

A folder declares itself in the same kind of header as a table.

```yaml
Folder ID: Sales.OrderExtract

Description: Customer orders created or changed each day, as exported by the order management system. Each file holds one day's new and changed orders; cancellations appear as a change of status.

Lineage: The order management system's nightly export, delivered by the vendor to the warehouse's SFTP server.

File key: "orders_*.csv"

Incremental: true
```

```python
"""
Folder ID: Sales.OrderExtract
Description: Customer orders created or changed each day, as exported by the order management system. Each file holds one day's new and changed orders; cancellations appear as a change of status.
Lineage: The order management system's nightly export, delivered by the vendor to the warehouse's SFTP server.
File key: "orders_*.csv"
"""

class Sales__OrderExtract(Folder):
    def read(self):
        staging = self.staging_folder()
        for name, content in fetch_new_extracts(since=self.bookmark()):
            (staging.path / name).write_bytes(content)
        return staging
```

## Keys

| Key | Required | Default | Meaning |
|---|---|---|---|
| `Folder ID` | Yes | | The folder's identity, as `Schema.Object`. It must agree with the file's name and location. |
| `Description` | Yes | | The business concept the files represent, in business terms, including how they are acquired and how far back they reach. |
| `Lineage` | Yes | | Where the files come from, traced back until it can be followed outside the warehouse. |
| `Notes` | No | | Free text. |
| `Revision notes` | No | | Dated notes recording how the definition has changed. |
| `File key` | Yes | | One glob pattern, or a list of them, relative to the folder. Together they define which files the framework manages. Patterns may not be absolute or climb out of the folder. |
| `Incremental` | No | `true` | Whether the logic stages only new and changed files (`true`) or a complete snapshot of the managed set (`false`). |
| `Dependencies` | No | Inferred | The objects this folder reads. Inferred from the logic; when declared, the list replaces inference. See [Pipelines](/contract/pipelines/#dependencies). |
| `Static` | No | `false` | Load once. After a clean load, ordinary runs skip the folder. |
| `Prohibit rebuild` | No | `false` | When the definition changes, keep the existing files. |

Note the default. Files are usually acquired a few at a time, so a folder is incremental unless it says otherwise. A folder that receives a complete snapshot must declare `Incremental: false`.

## What the logic returns

The authored logic writes files into a staging area the framework provides for that load, then returns it.

| Declaration | The logic returns | Managed files not staged |
|---|---|---|
| `Incremental: false` | The staging area, holding the complete managed set. | Deleted. |
| `Incremental: true` | The staging area, holding new and changed files, and optionally a list of files to delete. Or nothing, when there is no work. | Kept. Only an explicit delete deletes. |

Files to delete are named by exact relative path. Each must match the `File key`, and none may also be staged.

## Guarantees

### Stage

**F1. Staging.** The framework must issue a staging area for each load, empty before the logic runs. The destination must not change until staging is complete and checked.

**F2. Ownership.** The framework manages exactly the files matching `File key`. It must not modify or delete files outside the patterns. A staged file that matches no pattern must be rejected, not published.

### Check

**F3. Genuine change.** For each staged file, the framework must determine whether it is an *insert* (a new path), an *update* (an existing path whose content differs), or *unchanged*. Unchanged files must not be rewritten.

**F4. Deletes.** For a snapshot folder, managed files absent from staging are deletes. For an incremental folder, only the files explicitly named for deletion are deletes.

**F5. Rejection.** Rejected files must be kept apart from the destination, with the reason for rejection, and must never be published. Whether a rejection fails the load or lets the accepted files proceed is the pipeline's fault-tolerance policy.

### Apply and record

**F6. Change record.** Every successful change must be recorded: which paths were inserted, updated and deleted, and when. For every managed file, the framework must know when it was first acquired and when its content last genuinely changed. These are the file equivalents of `Row insert datetime` and `Row update datetime`. The record is managed: the authored logic cannot write or delete it.

**F7. Reading changes.** A consumer must be able to ask which files were inserted or updated after a given datetime, and which were deleted after it. This is how a [table](/contract/tables/) reads a folder incrementally, using its own [bookmark](/contract/pipelines/#the-bookmark).

**F8. Log and statistics.** Every load attempt must be logged with its outcome and any failure message. Every completed load must record the files staged, inserted, updated, deleted and rejected.

**F9. Catalogue.** The declaration must be recorded in the same queryable catalogue as tables.

### Recover

**F10. Safe rerun.** A failed load must leave the destination unchanged, or in a state from which an ordinary rerun produces the correct result. Its staging area should be kept for inspection until the next load.

## Conformance tests

| Test | Expected result |
|---|---|
| Stage the same files twice. | The second load records no inserts or updates. |
| Stage a file with the same name and different content. | One update, with a new change datetime. |
| Leave a file out of an incremental load. | The file is kept. |
| Leave a file out of a snapshot load. | The file is deleted, and the deletion is in the change record. |
| Stage a file that matches no `File key` pattern. | The file is rejected and not published. |
| Place an unrelated file beside the managed set. | No load touches it. |
| Ask for files changed since a datetime. | Exactly the files inserted or updated after it. |

The reasoning is in [Acquiring information](/docs/efficient-stable-pipeline/acquiring-information/).
