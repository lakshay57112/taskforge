import json
import click
import pytest


def test_r1_command_to_json_dict_without_context():
    @click.command(name="my_cmd")
    @click.option("--foo", help="Foo option.")
    @click.argument("bar")
    def my_cmd(foo, bar):
        """A sample command."""
        pass

    data = my_cmd.to_json_dict()
    assert isinstance(data, dict)
    assert data["name"] == "my_cmd"
    assert data["help"] == "A sample command."
    assert data["epilog"] is None
    assert data["short_help"] is None
    assert data["hidden"] is False
    assert data["deprecated"] is False
    assert isinstance(data["params"], list)
    assert len(data["params"]) == 2

    # Verify JSON serializability
    serialized = json.dumps(data)
    assert isinstance(serialized, str)


def test_r1_command_to_json_dict_with_context():
    @click.command(name="custom-name")
    def my_cmd():
        """Command with context."""
        pass

    with click.Context(my_cmd, info_name="explicit-name") as ctx:
        data = my_cmd.to_json_dict(ctx)
        assert data["name"] == "explicit-name"


def test_r2_group_and_command_collection_nested_commands():
    @click.group(help="Main group help.")
    @click.option("--verbose", is_flag=True)
    def cli():
        pass

    @cli.command()
    def sub1():
        """Subcommand one."""
        pass

    @cli.group()
    def subgroup():
        """Subgroup help."""
        pass

    @subgroup.command()
    def nested():
        """Nested command."""
        pass

    data = cli.to_json_dict()
    assert "commands" in data
    assert "sub1" in data["commands"]
    assert "subgroup" in data["commands"]

    sub1_data = data["commands"]["sub1"]
    assert sub1_data["name"] == "sub1"
    assert sub1_data["help"] == "Subcommand one."
    assert "commands" not in sub1_data

    subgroup_data = data["commands"]["subgroup"]
    assert subgroup_data["name"] == "subgroup"
    assert subgroup_data["help"] == "Subgroup help."
    assert "commands" in subgroup_data
    assert "nested" in subgroup_data["commands"]
    assert subgroup_data["commands"]["nested"]["name"] == "nested"

    # Test CommandCollection
    col = click.CommandCollection(name="my-col", sources=[cli])
    col_data = col.to_json_dict()
    assert "commands" in col_data
    assert "cli" in col_data["commands"] or len(col_data["commands"]) > 0


def test_r3_context_to_json_help():
    @click.group(name="cli")
    def cli():
        """CLI root."""
        pass

    @cli.command()
    def status():
        """Check status."""
        pass

    with click.Context(cli, info_name="cli") as ctx:
        # Without indent
        json_str = ctx.to_json_help()
        parsed = json.loads(json_str)
        assert parsed["name"] == "cli"
        assert "status" in parsed["commands"]

        # With indent
        indented_str = ctx.to_json_help(indent=4)
        assert "\n    " in indented_str
        parsed_indented = json.loads(indented_str)
        assert parsed_indented["help"] == "CLI root."


def test_r4_parameter_attributes_exposure():
    @click.command()
    @click.option(
        "-f",
        "--file",
        "filename",
        type=click.Path(exists=True),
        required=True,
        nargs=1,
        multiple=True,
        default=("default.txt",),
        envvar="MY_FILE",
        help="Path to file.",
    )
    @click.option("--flag", is_flag=True, flag_value=True, help="A flag.")
    @click.option("--count-opt", count=True, help="Count opt.")
    @click.argument("target", required=False, default="localhost")
    def app(file, flag, count_opt, target):
        pass

    data = app.to_json_dict()
    params = data["params"]
    assert len(params) == 4

    # Option check
    file_param = params[0]
    assert file_param["name"] == "filename"
    assert file_param["param_type_name"] == "option"
    assert "-f" in file_param["opts"]
    assert "--file" in file_param["secondary_opts"] or file_param["secondary_opts"] == ["--file"] or "--file" in file_param["opts"]
    assert isinstance(file_param["type"], dict)
    assert file_param["required"] is True
    assert file_param["nargs"] == 1
    assert file_param["multiple"] is True
    assert file_param["default"] == ["default.txt"] or file_param["default"] == ("default.txt",)
    assert file_param["envvar"] == "MY_FILE"
    assert file_param["help"] == "Path to file."
    assert "is_flag" in file_param
    assert "prompt" in file_param

    # Flag specific attributes
    flag_param = params[1]
    assert flag_param["is_flag"] is True
    assert flag_param["flag_value"] is True

    # Count specific attributes
    count_param = params[2]
    assert count_param["count"] is True

    # Argument check
    target_param = params[3]
    assert target_param["name"] == "target"
    assert target_param["param_type_name"] == "argument"
    assert target_param["required"] is False
    assert target_param["default"] == "localhost"


def test_r5_sentinels_and_non_serializable_objects():
    @click.command()
    @click.option("--val", default=None)
    @click.option("--choice-opt", type=click.Choice(["a", "b"]))
    def sample(val, choice_opt):
        pass

    data = sample.to_json_dict()
    # Must be fully JSON serializable without raising TypeError
    json_bytes = json.dumps(data)
    assert isinstance(json_bytes, str)

    param_default = data["params"][0]["default"]
    assert param_default is None or isinstance(param_default, (str, int, float, bool, list, dict))


def test_r6_existing_behaviors_unchanged():
    @click.command()
    @click.option("--name", default="World", help="Who to greet.")
    def hello(name):
        click.echo(f"Hello {name}!")

    runner = click.testing.CliRunner()
    result = runner.invoke(hello, ["--name", "Click"])
    assert result.exit_code == 0
    assert result.output == "Hello Click!\n"

    # Standard to_info_dict on command should still exist and work independently
    info_dict = hello.to_info_dict()
    assert isinstance(info_dict, dict)
    assert info_dict["name"] == "hello"

    # Standard help output remains unchanged
    help_result = runner.invoke(hello, ["--help"])
    assert help_result.exit_code == 0
    assert "Show this message and exit." in help_result.output
