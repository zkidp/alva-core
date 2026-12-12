"""04F-ready runner: frozen 04B transport with the 04E action-drain loop."""
import sys
from action_drain import frozen, execute_loop


if __name__ == '__main__':
    frozen.execute_loop = execute_loop
    raise SystemExit(frozen.main())
