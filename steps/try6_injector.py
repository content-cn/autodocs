"""Demo: which tool calls the failure switch fails, for two settings."""

from tools_2_failure_injector import FailureInjector

for setting in ("2,3", "every"):
    switch = FailureInjector(setting)
    print(f"{setting!r}:", [switch.should_fail() for _ in range(5)])
