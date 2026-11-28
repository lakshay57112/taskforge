import datetime
import pytest
import click


def test_r1_public_api_exposure_and_class_definition():
    """R1: Define a Duration parameter type class in click.types and re-export it as click.Duration.
    Duration must inherit from click.ParamType and have its class attribute name set to "duration".
    Its constructor must accept min and max bounds.
    """
    assert hasattr(click, "Duration")
    duration_type = click.Duration(min="1s", max="1h")
    assert isinstance(duration_type, click.ParamType)
    assert duration_type.name == "duration"
    assert duration_type.min == datetime.timedelta(seconds=1)
    assert duration_type.max == datetime.timedelta(hours=1)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("500ms", datetime.timedelta(milliseconds=500)),
        ("10s", datetime.timedelta(seconds=10)),
        ("2h", datetime.timedelta(hours=2)),
        ("1m30s", datetime.timedelta(minutes=1, seconds=30)),
        ("1h30m10s", datetime.timedelta(hours=1, minutes=30, seconds=10)),
        ("1w 2d", datetime.timedelta(weeks=1, days=2)),
        ("  5S ", datetime.timedelta(seconds=5)),
        ("1D 2H 3M 4S 500MS", datetime.timedelta(days=1, hours=2, minutes=3, seconds=4, milliseconds=500)),
    ],
)
def test_r2_parsing_duration_strings(value, expected):
    """R2: Duration.convert must parse duration strings with various units into timedelta objects."""
    duration_type = click.Duration()
    result = duration_type.convert(value, None, None)
    assert result == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (datetime.timedelta(seconds=45), datetime.timedelta(seconds=45)),
        (30, datetime.timedelta(seconds=30)),
        (1.5, datetime.timedelta(seconds=1.5)),
        ("90", datetime.timedelta(seconds=90)),
        ("45.5", datetime.timedelta(seconds=45.5)),
    ],
)
def test_r3_direct_numeric_and_timedelta_inputs(value, expected):
    """R3: Direct timedelta instances and numeric/numeric-string inputs are converted to seconds timedelta."""
    duration_type = click.Duration()
    result = duration_type.convert(value, None, None)
    assert result == expected


def test_r4_bounds_validation_success():
    """R4: Values within min and max bounds pass validation."""
    duration_type = click.Duration(min="10s", max="1m")
    result = duration_type.convert("30s", None, None)
    assert result == datetime.timedelta(seconds=30)


@pytest.mark.parametrize(
    ("min_bound", "max_bound", "value"),
    [
        ("10s", "1m", "5s"),
        ("10s", "1m", "90s"),
        (datetime.timedelta(seconds=5), datetime.timedelta(seconds=10), 12),
    ],
)
def test_r4_bounds_validation_failure(min_bound, max_bound, value):
    """R4: Values out of bounds raise click.BadParameter."""
    duration_type = click.Duration(min=min_bound, max=max_bound)
    with pytest.raises(click.BadParameter):
        duration_type.convert(value, None, None)


@pytest.mark.parametrize(
    "value",
    [
        "",
        "abc",
        "500x",
        "1y",
        "1.2.3s",
        "invalid",
    ],
)
def test_r5_invalid_input_handling(value):
    """R5: Invalid duration strings or unsupported units raise click.BadParameter."""
    duration_type = click.Duration()
    with pytest.raises(click.BadParameter) as exc_info:
        duration_type.convert(value, None, None)
    assert value in str(exc_info.value)


def test_r6_non_interference_and_default_behavior():
    """R6: Calling a Duration instance with None returns None, and standard parameter types remain unaffected."""
    duration_type = click.Duration()
    assert duration_type(None) is None

    int_type = click.INT
    assert int_type.convert("123", None, None) == 123


def test_integration_click_command_option(runner):
    """Integration test using Click CLI runner with click.Duration option."""
    @click.command()
    @click.option("--timeout", type=click.Duration(min="1s", max="1h"))
    def run(timeout):
        if timeout is None:
            click.echo("No timeout")
        else:
            click.echo(f"Timeout in seconds: {timeout.total_seconds()}")

    result = runner.invoke(run, ["--timeout", "1m30s"])
    assert result.exit_code == 0
    assert "Timeout in seconds: 90.0" in result.output

    result_invalid = runner.invoke(run, ["--timeout", "500x"])
    assert result_invalid.exit_code != 0
    assert "Error: Invalid value for '--timeout':" in result_invalid.output
    assert "500x" in result_invalid.output
