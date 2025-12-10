#!/bin/bash
set -e

# If the first argument is a command, run it
if [ "$#" -gt 0 ]; then
    exec "$@"
fi

# Otherwise drop to shell
exec /bin/bash
