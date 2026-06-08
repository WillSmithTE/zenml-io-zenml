import io

import pytest
from rich.console import Console

from zenml.cli import utils as cli_utils
from zenml.console import zenml_custom_theme
from zenml.models import Page, PipelineFilter


def test_print_page_info_does_not_render_backticks(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    output = io.StringIO()
    test_console = Console(
        file=output,
        force_terminal=False,
        theme=zenml_custom_theme,
        width=100,
    )
    monkeypatch.setattr(cli_utils, "console", test_console)

    page = Page(index=1, max_size=10, total_pages=1, total=1, items=[])
    cli_utils.print_page_info(page)

    rendered_output = output.getvalue()
    assert rendered_output == (
        "Page (1/1), 1 items found for the applied filters.\n"
    )
    assert "`" not in rendered_output
    assert "[cyan]" not in rendered_output


def test_hydrated_only_columns_include_metadata_fields() -> None:
    """Metadata-only fields are reported as requiring hydration."""
    hydrated_only = cli_utils._get_hydrated_only_columns_for_filter(
        PipelineFilter
    )
    # `description` lives in PipelineResponseMetadata and is only available
    # when the list call is hydrated.
    assert "description" in hydrated_only
    # `name` lives on the response body and is always available.
    assert "name" not in hydrated_only


@pytest.mark.parametrize(
    "columns, expected",
    [
        ("description", True),
        ("id,name,description", True),
        ("DESCRIPTION", True),
        ("all", True),
        ("id,name", False),
        ("", False),
        ("   ", False),
        ("unknown_column", False),
    ],
)
def test_requires_hydration(columns: str, expected: bool) -> None:
    """Hydration is requested only when a metadata column is selected."""
    assert (
        cli_utils._requires_hydration(PipelineFilter, columns) is expected
    )
