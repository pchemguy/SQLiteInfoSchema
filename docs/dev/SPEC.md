# SQLite Info Schema specification

The custom SQLite build registers one read-only module, `infoschema_helper`, and the three fixed arities of the activation function `isa` on each connection. All reflect the calling connection. Registration remains available under either startup policy.

## Query and creation forms

```sql
ATTACH ':memory:' AS aux;
CREATE TABLE aux.sample(id);
SELECT * FROM infoschema_helper();
SELECT * FROM infoschema_helper('aux');
CREATE VIRTUAL TABLE temp.aux_catalog USING infoschema_helper(aux);
CREATE VIRTUAL TABLE temp.aux_tables USING infoschema_helper(aux, 'tables');
CREATE VIRTUAL TABLE temp.module_inventory USING infoschema_helper(NULL, 'module_list');
CREATE VIRTUAL TABLE temp.aux_stats USING infoschema_helper(aux, 'stats');
```

The eponymous query always selects the full catalog. Named instances use the full catalog when the second creation argument is omitted. Otherwise select one of the catalog, inventory, or statistics sources listed under [Companion views](#companion-views), or use the `table_xinfo` column metadata source. An unquoted identifier or a quoted selector is accepted case-insensitively. A malformed schema argument, an unknown selector, or extra creation arguments cause a SQLite error. The instance's schema determines where its SQL object lives. Its effective schema argument determines which catalog it reads.

| Input | Named instance creation | Query or hidden constraint |
| --- | --- | --- |
| Omitted | Default to `main`. | Use the creation default for a named instance and `main` for the eponymous query. |
| NULL | A bare case-insensitive `NULL` token sets the default to `main`. | SQL NULL explicitly selects `main` even if a named instance was created with another default. |
| Empty or whitespace-only name | A quoted empty or whitespace-only name defaults to `main`. | Explicitly select `main`. |
| Nonblank schema | After removing any enclosing quotes, the identifier must match `[A-Za-z_][A-Za-z0-9_]*`. Quoted `'NULL'` is a literal schema name. | Pass TEXT, including a bound parameter. Preserve its characters, including leading and trailing spaces. The text `'NULL'` is a literal schema name. |
| Invalid input | Reject malformed syntax. | Reject non-TEXT values other than SQL NULL and embedded NUL bytes. |

The full catalog, typed catalogs, and stats expose one hidden `schema TEXT` column. A caller can supply one argument or use an equality on that column. The scan reports a SQLite error if the effective schema is unavailable. An inventory instance validates the first creation argument by the same grammar and then ignores it. Inventory instances have no hidden input and accept zero query arguments.

## Providers and result behavior

- **Full catalog.** Returns `rowid INTEGER`, `type TEXT`, `name TEXT`, `tbl_name TEXT`, and `sql TEXT` ordered by `type, tbl_name, name`. The rowid is the source catalog rowid. Includes SQLite-internal entries and preserves SQL NULL, including a generated index with no stored SQL.
- **Typed catalogs.** Independent `tables`, `views`, `indexes`, and `triggers` instances project their respective catalog types in the order shown in the view table, with TEXT visible columns. Independent tables and indexes use a fixed `GLOB 'sqlite_*'` exclusion. Independent views and trigger instances include all rows of their matching catalog type.
- **Companion table and view metadata.** The `"~tables"` and `"~views"` helpers join `pragma_table_list()` for the effective schema to its catalog by name and catalog kind. They expose `name TEXT, type TEXT, ncol INTEGER, wr INTEGER, strict INTEGER, sql TEXT` with a trailing hidden `schema TEXT` selector. The table helper orders by `type, name` and includes ordinary, virtual, and shadow tables. The view helper orders by `name` and reports type `'view'`. The PRAGMA supplies the classification, column count including generated and hidden columns, and the WITHOUT ROWID and STRICT flags. The catalog supplies the stored SQL. SQLite can report a zero column count for a view whose columns it has yet to resolve.
- **Column metadata.** The read-only `table_xinfo` source is available as `"~table_xinfo"(schema, table)` in every activated companion. It returns `cid INTEGER, name TEXT, type TEXT, "notnull" INTEGER, dflt_value TEXT, pk INTEGER, hidden INTEGER` with the values, storage classes, and order of `PRAGMA schema.table_xinfo(table)`. Its trailing hidden TEXT inputs are `schema` and `table`. An omitted schema uses the creation default, which is `main` for the companion helper. SQL NULL and blank schema text select `main`. An omitted table, SQL NULL, or blank table text selects `sqlite_schema` in the effective schema. A single positional argument supplies the schema, and a table equality can supply the table on its own. Both inputs accept text, including bound or quoted names. An invalid value type, embedded NUL, or unavailable schema produces an error. An absent object in an existing schema produces zero rows. SQLite supplies metadata for tables, views and virtual tables, including generated and hidden columns, independent of `hide_system`. The helper supports both trust settings and respects PRAGMA authorization. See the [native comparison query](spec/shortcuts.md#companion-column-metadata).
- **Table and view column listings.** The companion-only `"~tables_columns"(schema)` and `"~views_columns"(schema)` helpers join the corresponding `"~tables"` or `"~views"` listing to `"~table_xinfo"` for each relation in the selected database. The first visible column is TEXT `table_name` or `view_name`. The remaining visible columns use the native column metadata declaration above. A single trailing hidden TEXT `schema` reports the effective selector. Omitted, NULL or blank input selects `main`. Table membership follows live `hide_system` through the catalog source. View membership covers every view in the target schema. Empty listings return zero rows, and native metadata errors and authorization failures propagate. Both helpers are read-only and support either trust setting. Use an outer `ORDER BY` to request a particular order.
- **Inventories.** Read native PRAGMAs on the calling connection in native scan order. The `module_list` instance declares `name TEXT`. The other inventories have untyped visible columns. The compile-options instance returns TEXT values, splitting each raw option at the first equals sign. A bare option and an empty suffix both yield an empty `value`. All later equals signs and quotes are preserved. Native scans do not register the table-valued PRAGMA adapters.
- **Statistics.** Returns sixteen ordered `name, value` rows with untyped declarations. `sqlite_version`, `source_id`, and `journal_mode` have TEXT values. The remaining measurements have INTEGER values. Headers, journal mode, and object counts refer to the effective schema. Companion stats count rows from each matching helper for that schema and compose those rows with the other measurements via `UNION ALL`. Independent stats count catalog objects directly and exclude system names from table and index totals. SQLite identity, build options and registry counts describe the calling connection. Function names are counted with `SELECT count(DISTINCT name) FROM pragma_function_list`. The module count excludes names matching the case-sensitive glob `pragma_*`. The [statistics reference query](spec/shortcuts.md#stats) lists the exact keys and order.

All providers are read-only and declared `SQLITE_VTAB_INNOCUOUS`. The eponymous catalog and named instances work in stored views and triggers with either `trusted_schema` setting. Persistent objects can reference named instances in their own schema. Native catalog and PRAGMA reads remain subject to the connection's authorizer. A new scan reflects the connection and transaction state visible to that scan, including uncommitted DDL and rollback. Empty results succeed. Prepare, step and allocation errors reach the caller. Cursors have independent lifetimes and scan positions. The full catalog's visible `rowid` retains its source value through filters and ordering.

## Activation

`isa([name [, prefix]])` is DIRECTONLY. Both arguments are TEXT. Omitted or empty values use `information_schema` and an empty prefix. Nonempty inputs must match `[A-Za-z_][A-Za-z0-9_]*` and cannot contain embedded NUL bytes. The alias rejects SQLite keywords and the reserved schema names `main` and `temp` case-insensitively. The validated prefix is applied verbatim to public view names.

A valid call on a connection with an owned companion is a no-op and returns zero. The lookup verifies the recorded attachment and its ownership-marked catalog view. With no owned companion the requested alias must be free. A successful call creates the private in-memory attachment, its config table, local backing tables, and views. Use SQLite's `DETACH DATABASE` to remove it and call `isa` again to choose a different alias or prefix. A failed operation reports the SQLite error, preserves application attachments, and attempts to remove any newly created incomplete companion. If cleanup also fails, the error includes that failure and the incomplete attachment is not recorded as owned.

A default build activates the companion during connection open. For future connections, a nonempty `OMIT_INFOSCHEMA_AUTOACTIVATE` process variable skips that step. `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE` omits it at build time. Manual activation remains available with either control. Automatic activation failure is a connection-open error. The supported amalgamated build can activate on a read-only main database or inside an open caller transaction or savepoint. Its initial attachment and schema survive caller rollback. Caller changes to other databases continue to follow SQLite's transaction rules.

## Companion configuration

The companion creates an ordinary table named `"~config"` and inserts `hide_system` with integer `1`. Its schema has a TEXT primary key `property` with `ON CONFLICT REPLACE` and a strict `ANY NOT NULL` column `value`. A plain `INSERT` sets or replaces the property and preserves the value's storage class.

| `hide_system` | Companion table and index scans |
| --- | --- |
| Numeric `0` or text `'0'` | Include all rows of the matching object type from the selected catalog. |
| Numeric `1` or text `'1'` | Exclude names matching `GLOB 'sqlite_*'`. |
| Missing or any other value | Exclude names matching `GLOB 'sqlite_*'`. |

The companion `"~tables"` and `"~indexes"` helpers read the property from their own companion alias for each new scan. The target schema argument selects the catalog to scan. The public views target `main`. Companion stats count the same helper rows for their effective schema. Both trust settings are supported and config reads are subject to the caller's authorizer.

Configuration writes are connection-local and follow SQLite transactions. Rolling back a write restores the previous value. Deleting the property applies the hidden default. Repeated activation preserves the setting on the active companion. A fresh activation after detachment inserts the default row.

## Companion views

Each row names one view, its same-schema backing instance, and the source it selects. The alias and prefix qualify the views. Every backing name starts with `~` and stays fixed under a custom view prefix. Use double quotes around the helper identifier in SQL, as in `information_schema."~tables"('aux')`. The view-name prefix grammar keeps view names distinct from these backing names. All schema-aware public views use `main`. Direct helper calls accept a per-query schema override. Inventory views read the calling connection. Each view preserves values from its backing instance and works with either trust setting.

| Base view | Backing table | Source selector | Visible columns | Plain scan order |
| --- | --- | --- | --- | --- |
| `main_schema` | `~catalog` | Omitted | `rowid, type, name, tbl_name, sql` | `type, tbl_name, name` |
| `tables` | `~tables` | `tables` | `name, type, ncol, wr, strict, sql` | `name` |
| `views` | `~views` | `views` | `name, type, ncol, wr, strict, sql` | `name` |
| `tables_columns` | `~tables_columns` | `tables_columns` | `table_name, cid, name, type, notnull, dflt_value, pk, hidden` | SQLite scan order |
| `views_columns` | `~views_columns` | `views_columns` | `view_name, cid, name, type, notnull, dflt_value, pk, hidden` | SQLite scan order |
| `indexes` | `~indexes` | `indexes` | `name, tbl_name, sql` | `tbl_name, name` |
| `triggers` | `~triggers` | `triggers` | `name, sql` | `name` |
| `databases` | `~databases` | `database_list` | `seq, name, file` | `seq` |
| `functions` | `~functions` | `function_list` | `name, builtin, type, enc, narg, flags` | `builtin, name, narg` |
| `modules` | `~modules` | `module_list` | `name` | `name` |
| `collations` | `~collations` | `collation_list` | `seq, name` | `seq` |
| `pragmas` | `~pragmas` | `pragma_list` | `name` | `name` |
| `compile_options` | `~compile_options` | `compile_options` | `name, value` | `name` |
| `stats` | `~stats` | `stats` | `name, value` | Measurement order |

Order keys are ascending. Ties may appear in either order. The functions view keeps every native registration, including overloads. The database view includes the companion and `temp` when open. The modules view excludes names matching the case-sensitive glob `pragma_*`. The `"~modules"` backing instance returns every registered module. SQLite evaluates outer predicates, joins, aggregates, limits, and explicit ordering. The [reference SQL](spec/shortcuts.md) provides the independent view comparisons.

## Acceptance

| Area | Observable checks |
| --- | --- |
| Initialization and scan ownership | Verify the actual built library and dispatcher. Exercise empty, restarted and independent scans, early close, and allocation, configuration, prepare and step failures. |
| Catalogs | Compare full and typed rows, declared columns, source rowids, schema defaults and overrides with SQLite. Include internal objects, quoted identifiers, transaction changes, and denied reads. |
| Column metadata | Compare the ordered native `table_xinfo` results for tables, views, and virtual tables. Include quoted and correlated arguments, schema and table defaults, generated and hidden columns, missing objects, authorization, and both trust settings. Compare the two relation column listings with native metadata per relation and verify live visibility and their public views. |
| Inventories and statistics | Compare every provider against native results under the same registration state. Check connection-local metadata, complete registry results from the module helper, filtered results from the modules view and statistics count, value types, partial or failed reads, and schema-specific measurements. |
| Lifecycle and views | Exercise manual and startup activation, custom aliases and literal prefixes, read-only main, detachment, open caller transactions, blocked creation, and cleanup. Check fourteen local mappings and their results under both trust settings. Verify repeated activation, rejection of a third argument, config replacement and storage classes, NULL rejection, filtering under both trust settings, rollback and reset, and parity between object counts and helper rows. |
| Consumers | Read persistent views and fire persistent triggers over local named providers after reopen under both trust settings. Reject row writes and run the cross-interface shell and Python comparisons. |

See the [delivery plan](PLAN.md) and [implementation tasks](TASKS.md) for executable verification boundaries.
