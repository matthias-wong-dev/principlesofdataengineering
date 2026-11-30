---
title: Pipelines
nav_title: Pipelines
url: /contract/pipelines/
weight: 3
label: Contract · Sheet 3
lede: The order objects load in, what happens when one fails, and the state a pipeline keeps about itself.
description: The data engineering contract for pipelines. Dependency order, failure, and pipeline state available to the pipeline's own logic, of which the minimum is the bookmark.
---

## Scope

A pipeline is every declared [table](/contract/tables/) and [folder](/contract/files/) in a project, and every run of them. This sheet covers what holds between objects: the order they load in, what happens when one fails, and the state the pipeline keeps.

## Declaration

A pipeline has no header of its own. It is declared by the objects in it. Two of their keys belong to the pipeline rather than to the object: `Dependencies`, which orders the run, and `Static`, which says an object loads only once.

A run is an invocation with a few options:

| Option | Meaning |
|---|---|
| Selection | Which objects to run, optionally with their ancestors or descendants. |
| Fault tolerant | Whether independent work continues after a failure. |
| Reload | Rebuild the selected tables from nothing. |
| Waive stability thresholds | Allow an intended large change, for this run only. |

## Dependencies

An object depends on every object it reads. The dependencies form a graph, and the graph decides the order of every run: producers before consumers.

Dependencies are usually **inferred**. The logic already says what it reads: a SQL query names its relations, and a Python program imports the objects it uses. The engineer should not have to say it twice, and a list kept by hand drifts from the code it describes.

They can also be **declared**, where inference is wrong or impossible: dynamic SQL, a read through a helper library, or a reference the framework cannot see.

```yaml
Table ID: HigherEducation.InstitutionStudentLoad
Description: The student load of each university each year, in equivalent full-time student load (EFTSL), by course level and discipline. Discipline describes the units studied, so one student's load can fall into several disciplines.
Lineage: HigherEducation.StudentLoad_Raw, summed over gender and liability, with each published name matched to its institution.
Dependencies:
  - HigherEducation.StudentLoad_Raw
  - Education.InstitutionPublishedName
```

| Declaration | Meaning |
|---|---|
| `Dependencies` absent | Inferred from the logic. |
| `Dependencies: [A, B]` | Exactly `A` and `B`. The list **replaces** inference; it does not add to it. |
| `Dependencies: []` | None, even if the logic appears to read other objects. |

Some things look like dependencies and are not. `Lineage` describes origin in prose. `Foreign keys` are logical relationships. Neither changes the order of a run. Only what an object reads does.

## State is part of the pipeline

A pipeline is not stateless. Every load leaves behind facts about itself: whether it succeeded, what it changed, how far it has read. Those facts are not a by-product for operators to inspect afterwards. They are an input to the next load.

So the contract requires two things of pipeline state. It must be *kept as data*, in the same catalogue as the declarations, not only in the run history of an orchestrator. And it must be *available to the pipeline itself*: an object's authored logic must be able to read its own state, in whatever language it is authored in, as part of deciding what to load.

The minimum is the bookmark.

## The bookmark

A **bookmark** is the instant immediately before an object's latest clean load began reading its sources.

It answers the one question every incremental load must answer: *from where?* The logic reads whatever its sources changed after the bookmark:

```text
change datetime > bookmark
```

The change datetime comes from the source: `Row update datetime` on a managed table, the change record on a managed folder, or whatever evidence an external source supplies. The bookmark comes from the consumer. Neither works alone. A bookmark without change datetimes says when the consumer last ran, but not what changed since. Change datetimes without a bookmark say what changed, but not relative to what.

A bookmark cannot be inferred from the target, for example from the largest datetime the target holds. A change may leave no row behind, as a delete does. A table with several sources has several clocks. A load that found nothing writes nothing. And a maximum cannot tell a clean boundary from a partial one. Progress has to be recorded, not inferred.

### Reading the bookmark

The logic reads its bookmark in its own language. In Weaver, for example:

```python
class HigherEducation__StudentLoad_Raw(Table):
    def read(self):
        workbooks = Files.HigherEducation__StudentLoadWorkbook
        changed = workbooks.files_since(self.bookmark())
        return unpivot_workbooks(changed)
```

```sql
select g.[Provider code], g.[Grant year], g.[Grant programme], g.[Amount]
from [HigherEducation].[ResearchGrantWorkbook_Raw] as g
where g.[Row update datetime] > (
    select [Bookmark datetime] from [_].[Bookmark]
    where [Item type] = 'Warehouse' and [Item name] = 'Education'
      and [Schema name] = 'HigherEducation' and [Object name] = 'ResearchGrantAllocation'
);
```

Both tables are declared `Incremental: true`. They return only what changed since the bookmark, so what they do not return must be left alone.

A framework may expose the bookmark differently. It must expose it to every language it supports.

## Guarantees

### Order

**P1. Inference.** Where `Dependencies` is absent, the framework must infer dependencies from the logic, in every language it supports, and must record what it inferred.

**P2. Declaration.** Where `Dependencies` is present, it must replace inference entirely. Every declared entry must resolve to a declared object; an entry that does not is an error, not a warning.

**P3. Order.** The framework must finish every producer before any consumer of it begins. Objects with no path between them may run concurrently.

**P4. Cycles.** Objects changed in one run must not form a cycle. A cycle among them must be rejected before any work starts.

**P5. Visible graph.** The resolved graph must be recorded in the catalogue, so that an engineer can ask what an object depends on and what depends on it.

### Failure

**P6. Outcomes.** Every object planned for a run must receive a recorded outcome: succeeded, succeeded with rejects, failed, aborted, blocked (an upstream object did not succeed), skipped, or pending (not reached).

**P7. Fail fast by default.** Without fault tolerance, the first failure must stop new work from starting. Its dependants are blocked.

**P8. Fault tolerance on request.** With fault tolerance, independent branches must continue, and an object with rejected rows may publish its accepted ones. A failure must never be reported as a success, and a run with any failure must not report itself as succeeded.

**P9. Rerun.** Rerunning from the current state must be a sufficient remedy for a failed run. The framework should be able to select only the objects that are not current.

### State

**P10. State as data.** For every loadable object, the framework must keep, in a queryable catalogue:

- its current load status;
- an append-only log of load attempts;
- change statistics for each completed load;
- its bookmark.

**P11. State available to the logic.** An object's authored logic must be able to read its own bookmark, in every language the framework supports.

**P12. One bookmark per consumer.** The bookmark belongs to the consumer, not the source. Two objects reading the same source keep separate bookmarks, and loading one must not move the other's.

**P13. The bookmark leads.** The bookmark must be set to the instant *before* the load began reading. A change that lands while the load is running is therefore later than the bookmark, and is read again by the next load rather than missed. Because a table applies only genuine changes ([T3](/contract/tables/#check)), reading a change twice does not duplicate it.

**P14. Only a clean load moves it.** The bookmark must advance only when a load completes cleanly, including a load that found nothing. It must not advance on a failed, aborted, blocked or skipped load, or on one that published with rejects. The next load then asks again for the same window.

**P15. A known starting point.** Before an object's first clean load, its bookmark must hold a fixed lower bound, such as `1900-01-01`, so that the first load reads all available history.

**P16. Reset on rebuild.** When an object is rebuilt or reloaded, its bookmark must be reset to the starting point, because the new object has processed nothing.

**P17. One time basis.** Bookmarks and the change datetimes of managed tables and folders must share one time basis, such as UTC, and must be written by the load itself. With dependency order (P3), this guarantees that everything a producer wrote carries a datetime earlier than its consumer's next bookmark.

## Conformance tests

| Test | Expected result |
|---|---|
| A load fails. | Its bookmark is unchanged. The next load reads the same window. |
| A load finds nothing to do. | It succeeds, and its bookmark advances. |
| A source row changes while its consumer is loading. | The next load reads it, and applies it exactly once. |
| Two tables read the same source; only one is loaded. | Only that table's bookmark moves. |
| A producer fails without fault tolerance. | Its consumers are blocked; nothing new starts; every planned object has an outcome. |
| A producer fails with fault tolerance. | Independent branches complete. The run reports partial success, not success. |
| A table is reloaded. | Its bookmark returns to the starting point, and the load reads all history. |
| The authored logic, in each supported language, asks for its bookmark. | It receives the same value. |
| A SQL table reads two tables and declares no dependencies. | Both are inferred, recorded, and loaded first. |
| The same table declares `Dependencies: [Abs.SchoolsCensus_Raw]`. | Only `Abs.SchoolsCensus_Raw` is a dependency. |
| A table declares a dependency on an object that does not exist. | The declaration is rejected before any work starts. |

The reasoning is in [Load mechanics](/docs/efficient-stable-pipeline/load-mechanics/#log-bookmarks-and-change-statistics), [Tracking changes](/docs/efficient-stable-pipeline/tracking-changes/) and [Load dependencies](/docs/efficient-stable-pipeline/load-dependencies/).
