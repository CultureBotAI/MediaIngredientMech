"""Register early diagnostics on the controller before xdist delegates discovery."""

pytest_plugins = ("tests.ci_failure_locations",)
