# Steam root dispatcher and DXMT failure fixtures

Build both sources with the i386 and x86-64 MinGW GCC toolchains using
`-std=gnu17 -O2 -g -Wall -Wextra -Werror` and link with
`-ld3d11 -ldxgi -luuid -luser32 -lgdi32`.
Run through the authenticated packaged Cider CLI with `run --wait` in a
dedicated no-account bottle initialized on the matched, nondefault protocol
966 candidate from [research 169](../../../docs/research/169-steam-remote-startup-timeout-20261113.md).
Bind the executable, engine and prefix DLL hashes and the exact session before
accepting results. Do not run these in a user Steam or HYP bottle.

For `dispatcher.c`, set `DXMT_ALLOW_CROSS_PROCESS_SWAPCHAIN=1` and
`WINEMAC_EXPERIMENTAL_REMOTE_RENDERER=1`. Enable the `macdrv` and `msg` traces.
Require the owner to publish a root endpoint before releasing the peer. While
the owner waits without pumping, require successful transport to that endpoint
and the real install/active records for the exact root, child, context, lease
and ticket. Require 4,096 red producer pixels, `Present` success, the zero
peer and CLI exits, and the posted canary delivered only after the wait.

For `view-failure.c`, set `DXMT_ALLOW_CROSS_PROCESS_SWAPCHAIN=1` and leave
`WINEMAC_EXPERIMENTAL_REMOTE_RENDERER` unset. Use
`WINEDEBUG=-all,fixme+macdrv,+loaddll` to observe the actual foreign-child
rejection and builtin load. Require the v4 DXMT diagnostic, the expected
invalid-call and failure HRESULTs with null outputs, a real local back buffer,
and zero peer and CLI exits.

Both trials require no surviving processes in the test scope. The dispatcher
pixel result describes the producer buffer. Neither fixture establishes
physical output, Steam login, game compatibility or performance.
