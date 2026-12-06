#!/bin/bash
# Atajo de run_flask.sh: misma imagen, mismo puerto y mismas variables (IMAGE, FLASK_ENV, SECRET_KEY).
exec "$(dirname "$0")/run_flask.sh" "$@"
