# SQLite image identity

Keep the [activation architecture](../../ARCHITECTURE.md) and the existing stats descriptor. Register one scalar during connection initialization. Activating, detaching or renaming the schema only changes how the public view is addressed.

A loadable extension receives the host's own API table address. Bind that address to the SQL function on the connection during initialization. Do not consult the extension's most recently initialized API table to choose the image at query time. In the amalgamation, use an object with static storage in the same image as SQLite.

Use platform loader APIs to translate the address when the scalar runs. Return the loader spelling as a scalar string, including a relative name or path-list separator. If no usable name is available, return NULL. Store no process-wide path cache.

Keep declaration, implementation, registration and the extra stats term under the existing nonzero environment guard. The scalar is innocuous so stored SQL can read the location even with schema trust disabled. Document the disclosure with the build switch.
