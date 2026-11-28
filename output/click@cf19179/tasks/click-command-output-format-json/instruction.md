# Built-In Structured JSON Help and Info Serialization for Commands and Parameters

## Background
Click currently provides the `to_info_dict()` method on `Context`, `Command`, and `Parameter` objects to gather structural metadata about a command-line interface. However, callers lack a direct, standardized method on `Command` to produce a complete, JSON-compatible dictionary describing the command along with its parameters and subcommands, and lack a convenient mechanism on `Context` to render structured help output. This feature adds built-in structured JSON serialization methods `click.Command.to_json_dict()` and `click.Context.to_json_help()`, enabling automated tools, external wrappers, and shell integrations to inspect CLI interfaces programmatically without screen-scraping help text.

## Requirements
- R1: Add the public method `click.Command.to_json_dict(ctx: Context | None = None) -> dict[str, t.Any]`. When `ctx` is `None`, it must create a temporary context using `Context(self, info_name=self.name)` during serialization. The returned dictionary must be fully JSON-serializable (containing only dictionaries, lists, strings, numbers, booleans, and `None`) and include keys for command metadata (`name`, `help`, `epilog`, `short_help`, `hidden`, `deprecated`), parameters (a list of dictionaries produced by each parameter's serialization), and where applicable, subcommands and multi-command flags (such as `chain`). For `Command` objects, the `"commands"` key should be omitted or not present, whereas `Group` and `CommandCollection` must include it as specified in R2.
- R2: For `click.Group` and `click.CommandCollection`, `to_json_dict()` must include a `"commands"` key mapping each subcommand name (string) to its respective JSON-serializable command dictionary, recursively traversing the subcommand hierarchy using appropriate sub-contexts created via each subcommand's `make_context` or `to_json_dict(sub_ctx)`. Multi-command specific attributes like `chain` (boolean) and `allow_extra_args`, `allow_interspersed_args`, `ignore_unknown_options` (where applicable on `Group`) must be included in the command dictionary.
- R3: Add the public method `click.Context.to_json_help(indent: int | None = None) -> str`. This method must call the current context's command `to_json_dict(self)` and return the result serialized to a JSON formatted string using `json.dumps()`. The `indent` parameter must be passed directly to `json.dumps()` (defaulting to `None` if not provided). Ensure keys are sorted or default json serialization settings match standard Python `json.dumps()` conventions while guaranteeing strict JSON compatibility.
- R4: Parameter serialization via `Parameter.to_info_dict()` or its integration into command serialization must correctly expose parameter attributes including `name`, `param_type_name`, `opts`, `secondary_opts`, `type` (as a dictionary from `ParamType.to_info_dict()`), `required`, `nargs`, `multiple`, `default`, `envvar`, and `help`. For `Option` and `Argument` subclasses, parameter-specific attributes (`is_flag`, `flag_value`, `count`, `prompt`) must also be included without raising serialization errors. If `default` is a callable, it must be converted to `None` or its string/serializable representation so that serialization never fails.
- R5: All values contained within the dictionaries returned by `to_json_dict()` must be strictly JSON-serializable primitive types. Any internal Click sentinels (such as `UNSET`, `ParameterSource` enums, or other custom enums) or non-serializable objects (such as callables or complex types) must be converted or unwrapped to JSON-compatible equivalents (e.g., `None`, strings via `str()`, or primitive values where appropriate).
- R6: Existing command execution, parsing, help formatting, and standard `to_info_dict()` behaviors must remain completely unchanged when these new methods are not invoked.

## Examples

### Example 1: Exporting a basic command to a JSON dictionary
```python
import click

@click.command()
@click.option("--count", default=1, help="Number of greetings.")
@click.argument("name")
def hello(count, name):
    """Simple program that greets NAME for a total of COUNT times."""
    pass

data = hello.to_json_dict()
print(data["name"])
print(data["help"])
print(data["params"][0]["name"], data["params"][0]["default"])
```
Output:
```text
hello
Simple program that greets NAME for a total of COUNT times.
count 1
```

### Example 2: Generating structured JSON help string from a Context
```python
import click

@click.group()
def cli():
    """Main CLI group."""
    pass

@cli.command()
def sub():
    """Subcommand help."""
    pass

with click.Context(cli) as ctx:
    json_str = ctx.to_json_help(indent=2)
    print(json_str)
```
Output:
```text
{
  "name": "cli",
  "params": [],
  "help": "Main CLI group.",
  "epilog": null,
  "short_help": null,
  "hidden": false,
  "deprecated": false,
  "commands": {
    "sub": {
      "name": "sub",
      "params": [],
      "help": "Subcommand help.",
      "epilog": null,
      "short_help": null,
      "hidden": false,
      "deprecated": false
    }
  },
  "chain": false
}
```

## Constraints
- Do not introduce any new third-party dependencies; use only the Python standard library's `json` module and existing Click internals.
- Ensure all methods adhere strictly to Python type annotation standards and existing code style conventions in `src/click/core.py`.
- Serialization must execute deterministically without relying on network access, filesystem state, or wall-clock time.
