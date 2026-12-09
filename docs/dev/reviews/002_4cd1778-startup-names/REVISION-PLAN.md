# Configure automatic activation names

Campaign 002_4cd1778-startup-names starts at main commit 4cd1778514d3f82f99398200f2576039626362aa and returns to main.

- A-001. Read SQLITE_INFOSCHEMA_NAME and SQLITE_INFOSCHEMA_SUFFIX independently during automatic activation. Apply the same defaults and validation as isa(), preserve both omission controls, and keep explicit activation independent of the environment. Verify startup, failure, and subsequent manual activation with the bundled core and loadable extension. Exercise the writable DB Browser and SQLiteStudio workflows.
