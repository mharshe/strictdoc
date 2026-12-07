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
