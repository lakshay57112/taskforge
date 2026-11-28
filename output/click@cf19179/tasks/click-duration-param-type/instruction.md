# Duration Parameter Type for Time Duration Strings

Background:
Click provides standard parameter types such as `INT`, `FLOAT`, `DateTime`, and `Choice` to parse command-line arguments into Python objects. CLI tools frequently require duration inputs (such as timeout periods or cache expiration times) specified in human-readable units like `10s`, `1m30s`, `2h`, or `500ms`. Currently, applications must manually parse these strings. Adding a dedicated `Duration` parameter type standardizes duration parsing and validation across Click applications, converting duration inputs into standard `datetime.timedelta` objects.

## Requirements

- R1: **Public API Exposure and Class Definition**
  Define a `Duration` parameter type class in `click.types` and re-export it as `click.Duration`. `Duration` must inherit from `click.ParamType` (returning `datetime.timedelta`) and have its class attribute `name` set to `"duration"`. Its constructor must accept `min` and `max` bounds:
  `click.Duration(min: datetime.timedelta | str | float | int | None = None, max: datetime.timedelta | str | float | int | None = None)`

- R2: **Parsing Duration Strings**
  `Duration.convert` must parse duration strings containing integer or floating-point values paired with unit suffixes into `datetime.timedelta` objects. Supported unit suffixes (case-insensitive) are:
  - `ms`: milliseconds
  - `s`: seconds
  - `m`: minutes
  - `h`: hours
  - `d`: days
  - `w`: weeks
  Parsing must support single unit strings (e.g., `"500ms"`, `"10s"`, `"2h"`) and compound unit strings (e.g., `"1h30m10s"`, `"1w 2d"`). Leading and trailing whitespace, as well as whitespace between unit components, must be permitted. Quantities across components must be summed into a single `datetime.timedelta`.

- R3: **Direct Numeric and `timedelta` Inputs**
  If `value` is already an instance of `datetime.timedelta`, `Duration.convert` must return it directly (subject to bounds checking). If `value` is an `int` or `float` (or a string representing a numeric value without unit suffixes), `Duration.convert` must interpret the number as a duration in seconds and convert it to a `datetime.timedelta`.

- R4: **Bounds Validation**
  If `min` or `max` are specified (as `datetime.timedelta`, duration string, or numeric seconds), `Duration.convert` must validate that the parsed `timedelta` falls within the range `[min, max]` (inclusive):
  - If the parsed duration is strictly less than `min` or strictly greater than `max`, `Duration.convert` must raise `click.BadParameter` with a message describing the out-of-range value and acceptable range limits.

- R5: **Invalid Input Handling**
  If `value` cannot be converted (such as an empty string, invalid character sequence, unrecognized unit suffix like `"1y"`, or malformed float like `"1.2.3s"`), `Duration.convert` must raise `click.BadParameter` with an informative error message containing the invalid value string.

- R6: **Non-interference and Default Behavior**
  Calling a `Duration` instance with `value=None` must return `None`. Existing Click parameter types and CLI parsing mechanisms must remain unaffected when `click.Duration` is not used.

## Examples

### Basic Usage with Command Line Options

```python
import datetime
import click

@click.command()
@click.option("--timeout", type=click.Duration(min="1s", max="1h"))
def run(timeout: datetime.timedelta) -> None:
    click.echo(f"Timeout in seconds: {timeout.total_seconds()}")

if __name__ == "__main__":
    run(["--timeout", "1m30s"], standalone_mode=False)
```

**Output:**
```
Timeout in seconds: 90.0
```

### Invalid Duration Format Error

```python
import click

@click.command()
@click.option("--delay", type=click.Duration())
def run(delay) -> None:
    pass

if __name__ == "__main__":
    run(["--delay", "500x"])
```

**Output:**
```
Usage: run [OPTIONS]
Try 'run --help' for help.

Error: Invalid value for '--delay': '500x' is not a valid duration.
```

## Constraints

- Use only the Python standard library (`datetime`, `re`, etc.) and existing Click internals. No third-party dependencies may be added.
- Must operate deterministically without relying on wall-clock time or external state.
- The constructor parameter names `min` and `max` must be preserved.
