from strictdoc.formats.sdoc.models.node import SDocNode
from strictdoc.formats.sdoc.reader import SDReader

INPUT_SDOC = """\
[DOCUMENT]
TITLE: Test Doc

[GRAMMAR]
ELEMENTS:
- TAG: SECTION
  PROPERTIES:
    IS_COMPOSITE: True
    VIEW_STYLE: {style}
  FIELDS:
  - TITLE: TITLE
    TYPE: String
    REQUIRED: True
- TAG: REQUIREMENT
  FIELDS:
  - TITLE: UID
    TYPE: String
    REQUIRED: False
  - TITLE: STATEMENT
    TYPE: String
    REQUIRED: True
  - TITLE: STATUS
    TYPE: String
    REQUIRED: False

[[SECTION]]
TITLE: Section

[REQUIREMENT]
UID: R1
STATEMENT: First
STATUS: Draft

[REQUIREMENT]
UID: R2
STATEMENT: Second

[[/SECTION]]
"""


def _read_section(style: str) -> SDocNode:
    document = SDReader().read(INPUT_SDOC.format(style=style))
    section = document.section_contents[0]
    assert isinstance(section, SDocNode)
    return section


def test_table_list_section_exposes_rows_and_columns():
    section = _read_section("Table_List")

    assert section.is_table_section()
    rows = section.get_table_section_rows()
    assert [row.reserved_uid for row in rows] == ["R1", "R2"]
    assert all(row.is_table_section_row() for row in rows)
    assert section.get_table_section_columns() == [
        ("UID", "UID"),
        ("STATEMENT", "STATEMENT"),
        ("STATUS", "STATUS"),
    ]


def test_table_style_does_not_trigger_table_list():
    section = _read_section("Table")

    assert not section.is_table_section()
    assert not any(
        row.is_table_section_row()
        for row in section.section_contents
        if isinstance(row, SDocNode)
    )


MIXED_SDOC = """\
[DOCUMENT]
TITLE: Test Doc

[GRAMMAR]
ELEMENTS:
- TAG: SECTION
  PROPERTIES:
    IS_COMPOSITE: True
  FIELDS:
  - TITLE: TITLE
    TYPE: String
    REQUIRED: True
  - TITLE: VIEW_STYLE
    TYPE: String
    REQUIRED: False
- TAG: REQUIREMENT
  FIELDS:
  - TITLE: STATEMENT
    TYPE: String
    REQUIRED: True

[[SECTION]]
TITLE: Table section
VIEW_STYLE: Table_List

[REQUIREMENT]
STATEMENT: A

[[/SECTION]]

[[SECTION]]
TITLE: Default section

[REQUIREMENT]
STATEMENT: B

[[/SECTION]]
"""


def test_per_section_view_style_field():
    document = SDReader().read(MIXED_SDOC)
    table_section, default_section = document.section_contents
    assert isinstance(table_section, SDocNode)
    assert isinstance(default_section, SDocNode)

    assert table_section.is_table_section()
    assert not default_section.is_table_section()
    assert all(
        not row.is_table_section_row()
        for row in default_section.section_contents
        if isinstance(row, SDocNode)
    )


def test_section_field_overrides_grammar_style():
    sdoc = (
        INPUT_SDOC.format(style="Table_List")
        .replace(
            "  - TITLE: TITLE\n    TYPE: String\n    REQUIRED: True\n",
            "  - TITLE: TITLE\n    TYPE: String\n    REQUIRED: True\n"
            "  - TITLE: VIEW_STYLE\n    TYPE: String\n    REQUIRED: False\n",
            1,
        )
        .replace("TITLE: Section\n", "TITLE: Section\nVIEW_STYLE: Default\n")
    )
    section = SDReader().read(sdoc).section_contents[0]
    assert isinstance(section, SDocNode)
    assert not section.is_table_section()
