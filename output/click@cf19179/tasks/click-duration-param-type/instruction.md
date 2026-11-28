# Add Duration Parameter Type for Time Duration Parsing

## Background
Click provides several built-in parameter types (`IntParamType`, `FloatParamType`, `DateTime`, `UUIDParameterType`, etc.) to convert CLI arguments into native Python objects. However, Click currently lacks a parameter type for parsing human-readable duration strings (such as `'30s'`, `'15m'`, `'2h'`, `'1d'`, or `'1h30m'`). Adding a `click.Duration` parameter type allows CLI applications to accept duration values and automatically convert them into standard `datetime.timedelta` instances or `float` seconds.

## Requirements

- R1: Define the `Duration` class as a subclass of `click.ParamType` in `click.types`, and export it in both `click.types` and `click` as `click.Duration`. The instance attribute `name` must be set to `"duration"`. The class initializer must accept `as_timedelta: bool = True`.

- R2: `Duration.convert()` must parse duration strings containing one or more quantity-unit pairs. Supported unit suffixes are case-insensitive:
  - `s`: seconds (1 second)
  - `m`: minutes (60 seconds)
  - `h`: hours (3600 seconds)
  - `d`: days (86,400 seconds)
  - `w`: weeks (604,800 seconds)
  Quantities may be non-negative integers or floats (e.g., `'10s'`, `'1.5h'`). Multi-unit strings (e.g., `'1h30m'`, `'1d 12h'`, `'2w1d'`) must be parsed by summing all components. Leading, trailing, and inter-component whitespace must be ignored.

- R3: When `as_timedelta=True` (default), `Duration.convert()` must return a `datetime.timedelta` object representing the total parsed duration. When `as_timedelta=False`, `Duration.convert()` must return a `float` representing the total duration in seconds.

- R4: `Duration.convert()` must accept values that are already standard Python temporal/numeric types:
  - If `value` is a `datetime.timedelta` object, return `value` if `as_timedelta=True`, or `value.total_seconds()` as a `float` if `as_timedelta=False`.
  - If `value` is an `int` or `float` (representing seconds), return `datetime.timedelta(seconds=value)` if `as_timedelta=True`, or `float(value)` if `as_timedelta=False`.

- R5: If `value` is invalid (e.g., empty string, missing units like `'30'`, unrecognized units like `'10x'`, negative quantities like `'-5m'`, or arbitrary non-duration text), `Duration.convert()` must raise `click.BadParameter` with an error message containing `{value!r}` and indicating that it is not a valid duration.

- R6: Existing parameter types and CLI execution flows must remain unaffected when `Duration` is not used. `Duration.convert()` must handle `None` values by returning `None` directly (allowing base class handling or early return consistent with Click parameter types where `None` is passed through). Invoking a `Duration` instance with `value=None` must return `None`.

## Examples

### Using `click.Duration` with default `timedelta` output

```python
import click

@click.command()
@click.option("--timeout", type=click.Duration(), default="1h30m")
def main(timeout):
    click.echo(f"Type: {type(timeout).__name__}, Value: {timeout}")

# CLI execution:
# $ python app.py --timeout 45m
# Output: Type: timedelta, Value: 0:45:00
```

### Using `click.Duration` with float seconds output

```python
import click

@click.command()
@click.option("--delay", type=click.Duration(as_timedelta=False))
def main(delay):
    click.echo(f"Type: {type(delay).__name__}, Seconds: {delay}")

# CLI execution:
# $ python app.py --delay 1.5m
# Output: Type: float, Seconds: 90.0
```

## Constraints

- Use only the Python standard library (`datetime`, `re`, etc.) and Click's existing internal utilities. Do not introduce third-party dependencies.
- No network requests, file system time checks, or non-deterministic operations.
- Follow existing codebase style, type annotations, and docstring formatting in `click.types`.
