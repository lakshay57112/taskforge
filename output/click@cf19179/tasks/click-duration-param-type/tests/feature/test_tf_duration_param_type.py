import datetime

import pytest

import click


def test_r1_duration_class_and_exports():
    """R1: Duration subclass of ParamType, exported in click and click.types with name 'duration'."""
    assert hasattr(click, "Duration")
    assert hasattr(click.types, "Duration")
    assert click.Duration is click.types.Duration
    assert issubclass(click.Duration, click.ParamType)

    duration = click.Duration()
    assert duration.name == "duration"
    assert duration.as_timedelta is True

    duration_float = click.Duration(as_timedelta=False)
    assert duration_float.as_timedelta is False


@pytest.mark.parametrize(
    ("input_str", "expected_seconds"),
    [
        ("10s", 10.0),
        ("10S", 10.0),
        ("15m", 900.0),
        ("15M", 900.0),
        ("2h", 7200.0),
        ("2H", 7200.0),
        ("1d", 86400.0),
        ("1D", 86400.0),
        ("1w", 604800.0),
        ("1W", 604800.0),
        ("0s", 0.0),
    ],
)
def test_r2_single_units_case_insensitive(input_str, expected_seconds):
    """R2: Supported single unit suffixes s, m, h, d, w are case-insensitive."""
    duration = click.Duration()
    res = duration.convert(input_str, None, None)
    assert res == datetime.timedelta(seconds=expected_seconds)


@pytest.mark.parametrize(
    ("input_str", "expected_seconds"),
    [
        ("1.5h", 5400.0),
        ("0.5d", 43200.0),
        ("2.25m", 135.0),
    ],
)
def test_r2_float_quantities(input_str, expected_seconds):
    """R2: Quantities can be floats."""
    duration = click.Duration()
    res = duration.convert(input_str, None, None)
    assert res == datetime.timedelta(seconds=expected_seconds)


@pytest.mark.parametrize(
    ("input_str", "expected_seconds"),
    [
        ("1h30m", 5400.0),
        ("1d 12h", 129600.0),
        ("2w1d", 1296000.0),
        ("  1d   12h ", 129600.0),
        ("1h   30m", 5400.0),
    ],
)
def test_r2_multi_units_and_whitespace(input_str, expected_seconds):
    """R2: Multi-unit strings and whitespace handling."""
    duration = click.Duration()
    res = duration.convert(input_str, None, None)
    assert res == datetime.timedelta(seconds=expected_seconds)


def test_r3_return_types_as_timedelta_flag():
    """R3: Return timedelta when as_timedelta=True, or float when as_timedelta=False."""
    d_td = click.Duration(as_timedelta=True)
    res_td = d_td.convert("1h30m", None, None)
    assert isinstance(res_td, datetime.timedelta)
    assert res_td == datetime.timedelta(hours=1, minutes=30)

    d_fl = click.Duration(as_timedelta=False)
    res_fl = d_fl.convert("1h30m", None, None)
    assert isinstance(res_fl, float)
    assert res_fl == 5400.0


def test_r4_passthrough_timedelta_int_float():
    """R4: Accept timedelta, int, and float objects, converting based on as_timedelta."""
    d_td = click.Duration(as_timedelta=True)
    d_fl = click.Duration(as_timedelta=False)

    # timedelta input
    td_val = datetime.timedelta(minutes=5)
    assert d_td.convert(td_val, None, None) is td_val
    res_fl_td = d_fl.convert(td_val, None, None)
    assert isinstance(res_fl_td, float)
    assert res_fl_td == 300.0

    # int input
    res_td_int = d_td.convert(60, None, None)
    assert isinstance(res_td_int, datetime.timedelta)
    assert res_td_int == datetime.timedelta(seconds=60)
    res_fl_int = d_fl.convert(60, None, None)
    assert isinstance(res_fl_int, float)
    assert res_fl_int == 60.0

    # float input
    res_td_float = d_td.convert(12.5, None, None)
    assert isinstance(res_td_float, datetime.timedelta)
    assert res_td_float == datetime.timedelta(seconds=12.5)
    res_fl_float = d_fl.convert(12.5, None, None)
    assert isinstance(res_fl_float, float)
    assert res_fl_float == 12.5


@pytest.mark.parametrize(
    "invalid_val",
    [
        "",
        "30",
        "10x",
        "-5m",
        "abc",
        "1h 30",
        "1.5",
        "h30m",
    ],
)
def test_r5_invalid_duration_inputs_raise_bad_parameter(invalid_val):
    """R5: Invalid inputs raise BadParameter containing repr(value) and error explanation."""
    duration = click.Duration()
    with pytest.raises(click.BadParameter) as exc_info:
        duration.convert(invalid_val, None, None)

    msg = exc_info.value.format_message()
    assert repr(invalid_val) in msg
    assert "duration" in msg.lower()


def test_r6_none_value_returns_none():
    """R6: Invoking Duration with value=None returns None."""
    d_td = click.Duration(as_timedelta=True)
    d_fl = click.Duration(as_timedelta=False)

    assert d_td.convert(None, None, None) is None
    assert d_fl.convert(None, None, None) is None


def test_r6_cli_integration_and_error_handling(runner):
    """R6: CLI execution integration with options using Duration."""

    @click.command()
    @click.option("--timeout", type=click.Duration(), default="1h30m")
    @click.option("--delay", type=click.Duration(as_timedelta=False))
    def cli(timeout, delay):
        click.echo(f"timeout:{type(timeout).__name__}:{timeout}")
        click.echo(f"delay:{type(delay).__name__}:{delay}")

    # Execution with default and None
    res = runner.invoke(cli, [])
    assert res.exit_code == 0
    assert "timeout:timedelta:1:30:00" in res.output
    assert "delay:NoneType:None" in res.output

    # Explicit values via CLI
    res = runner.invoke(cli, ["--timeout", "45m", "--delay", "1.5m"])
    assert res.exit_code == 0
    assert "timeout:timedelta:0:45:00" in res.output
    assert "delay:float:90.0" in res.output

    # Invalid CLI option value
    res = runner.invoke(cli, ["--timeout", "bad_value"])
    assert res.exit_code != 0
    assert "'bad_value'" in res.output
    assert "duration" in res.output.lower()
