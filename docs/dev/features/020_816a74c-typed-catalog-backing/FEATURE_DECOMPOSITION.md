# Typed catalog helper interfaces

A typed catalog instance selects its declaration, schema-argument column position, and catalog query alongside the full catalog definition. The shared planner binds the hidden schema input for correlated and standalone scans. The cursor uses the existing schema-name parser, quoted catalog identifier, and statement lifecycle. Native inventory instances remain connection-wide and have no hidden schema input.

Companion activation creates the four local backing tables before their dependent views. The views use unqualified backing names within the companion and keep the existing projection and sort keys.
