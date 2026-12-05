# Companion relation column metadata design

Two named instances use the existing `infoschema_helper` module and carry the owning companion's attachment token. The helper names are `"~tables_columns"` and `"~views_columns"`. Both use the existing single-schema constraint and the standard statement cursor. The hidden schema column follows the eight visible columns.

Each scan resolves the token to the active companion. The query supplies the effective target schema once, joins the companion's matching `"~tables"` or `"~views"` listing to the companion's `"~table_xinfo"` using each relation's name, and exposes the effective schema in the hidden column. Qualifying both source instances by the owning alias prevents application objects from changing the join's providers. The catalog helper owns the live visibility policy and the column helper owns native metadata and authorization.

Activation creates both instances with the other named helpers and adds the two public views. Each public view selects the eight visible columns for `main` from its local instance. The existing alias, view prefix, innocuous declaration, and activation cleanup apply to both.
