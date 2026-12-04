# Companion-only registration

The initializer registers the shared named and eponymous catalog module and the three activation arities. Its activation path continues to create the companion backing tables and views. The catalog scan and cursor callbacks still own the surviving providers.

Remove the separate shortcut module descriptor, its registrations and fixed definitions. Keep shared metadata readers. The native stats module measurement counts every registry row. Activation validates the supplied prefix and uses it verbatim.
