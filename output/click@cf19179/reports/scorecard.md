# TaskForge run report

- Repository: `pallets/click` at `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1` (8.5.1)
- Model: `gemini-3.8-flash` (mode: live) - API calls: 63, cache hits: 0, tokens in/out: 1830106/87175
- Duration: 4412.0s
- Tasks built: **1** - distinct areas: 1 - distinct axes: 1 - rejected candidates: 15
- Local nop/oracle passed: 1/1 - Harbor validated: 1/1

## Tasks

| Task | Area | Axis | Reqs | F2P | Local nop/oracle | Harbor nop/oracle | Cheats caught | Mutation | Blind solve | Difficulty | Fix rounds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `click-duration-param-type` | types | parsing | 6 | 26 | 0.0 / 1.0 | 0.0 / [1.0, 1.0, 1.0] | 3/3 | 0.667 | 0/2 | hard | 1 |

## Variation: overlap of touched code (Jaccard, 0 = disjoint)

Max pairwise overlap: **0.0** - mean: 0.0

| | T1 |
|---|---|
| T1 `click-duration-param-type` | 1.0 |

## Rejected candidates

- `deprecated-parameter-support` (novelty): feature already exists upstream: [{"term": "deprecated=", "base_hits": ["cf19179e8e2fd54c601378cec9e0d21bb12b6fb1:src/click/core.py:3008:            deprecated=deprecated,"], "history_hits": ["5961d31
- `config-file-option-decorator` (build): local validation still failing after repairs: feature tests fail with the reference solution: tests/test_tf_config_file_option_decorator.py::test_r3_file_existence_validation_required, tests/test_tf_c
- `command-lifecycle-hooks` (build): local validation still failing after repairs: feature tests fail with the reference solution: tests/test_tf_command_lifecycle_hooks.py::test_r1_constructor_and_decorator_parameters, tests/test_tf_comm
- `custom-interactive-validator` (novelty): feature already exists upstream: [{"term": "value_proc", "base_hits": ["cf19179e8e2fd54c601378cec9e0d21bb12b6fb1:src/click/core.py:3551:            value_proc=lambda x: self.process_value(ctx, x),", "
- `shell-completion-custom-provider` (novelty): feature already exists upstream: [{"term": "shell_complete_callback", "base_hits": [], "history_hits": []}, {"term": "CompletionItem", "base_hits": ["cf19179e8e2fd54c601378cec9e0d21bb12b6fb1:src/click
- `context-custom-error-handler` (build): local validation still failing after repairs: feature tests pass before the feature exists: tests/test_tf_context_custom_error_handler.py::test_r6_no_exception_handler_defined_default_behavior_unchang
- `argument-nargs-range` (build): could not produce an applicable reference solution
- `argument-choice-type` (novelty): feature already exists upstream: [{"term": "Choice", "base_hits": ["cf19179e8e2fd54c601378cec9e0d21bb12b6fb1:src/click/__init__.py:57:from .types import Choice as Choice", "cf19179e8e2fd54c601378cec9e
- `context-help-formatter-factory` (novelty): feature already exists upstream: [{"term": "formatter_class", "base_hits": ["cf19179e8e2fd54c601378cec9e0d21bb12b6fb1:src/click/core.py:315:    formatter_class: type[HelpFormatter] = HelpFormatter", "
- `secure-password-confirmation-prompt` (novelty): feature already exists upstream: [{"term": "confirmation_prompt", "base_hits": ["cf19179e8e2fd54c601378cec9e0d21bb12b6fb1:src/click/core.py:2911:    :param confirmation_prompt: Prompt a second time to
- `custom-group-not-found-handler` (build): local validation still failing after repairs: feature tests fail with the reference solution: tests/test_tf_custom_group_not_found_handler.py::test_custom_handler_accepts_three_arguments, tests/test_t
- `context-color-override` (novelty): feature already exists upstream: [{"term": "color=None", "base_hits": [], "history_hits": ["0103c95 2021-04-23 add typing annotations", "5a77d69 2021-02-01 initial type checking configuration", "079f9
- `command-alias-routing` (build): local validation still failing after repairs: feature tests fail with the reference solution: tests/test_tf_command_alias_routing.py::test_r3_invoked_subcommand_resolved_name, tests/test_tf_command_al
- `parameter-dependency-validation` (build): could not produce an applicable reference solution
- `csv-parameter-type` (build): local validation still failing after repairs: feature tests pass before the feature exists: tests/test_tf_csv_parameter_type.py::test_r6_existing_parameters_unaffected
