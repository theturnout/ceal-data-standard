"""Parse tableschema to autogenerate documentation."""

import argparse
import re
import json
from pathlib import Path

from frictionless import Schema


def decorate_links(text, words):
    """
    Add rst-style references to words that appear in text.

    Positional arguments:
    text -- text to be parsed for references
    words -- words to look for in the provided text
    """
    regex = re.compile('(\\b(?:{})\\b)'.format('|'.join(words)))

    i = 0
    output = ''
    for match in regex.finditer(text):
        output += ''.join(
            [
                text[i : match.start()],
                ':ref:`',
                text[match.start() : match.end()],
                '`',
            ]
        )
        i = match.end()

    return ''.join([output, text[i:]])


def get_display_type(field):
    """
    Map a Frictionless field type to its display name for documentation.

    Uses the field's format (e.g. 'uri') when available, otherwise maps
    the Frictionless type to the name used in the data_types page.
    """
    if field.get('format') == 'uri':
        return 'uri'
    type_map = {
        'number': 'positive decimal (usd)',
        'integer': 'positive integer',
    }
    return type_map.get(field['type'], field['type'])


def create_docs(fields, output_file):
    """
    Create rst documentation fragment from tableschema fields.

    Positional arguments
    fields -- tableschema fields
    output_file -- path to write the rst fragment to
    """
    core_template = """{ref_label}

{name}
{name_header}
{data_type}

{constraints}

{description}

{enumerations}

"""
    data_type_reference_url_tmpl = '../data_types/#{}'
    field_names = [field['name'] for field in fields]
    data_types = sorted(set(get_display_type(field) for field in fields))

    with output_file.open('w') as rst:
        for field in fields:
            constraints = ''
            unique = ''
            enumerations = ''

            if 'constraints' in field:
                if 'required' in field['constraints']:
                    constraints = 'This field is required'
                if (
                    'unique' in field['constraints']
                    and field['constraints']['unique']
                ):
                    unique = 'and must be unique'

                if (
                    'required' in field['constraints']
                    or 'unique' in field['constraints']
                ):
                    constraints = ' '.join([constraints, unique]).strip() + '.'

                enum_list = []
                if (
                    'enum' in field['constraints']
                    or 'esb$enum' in field['constraints']
                ):
                    # For enums that cannot currently be enforced using
                    # tableschema tools we still want them in our
                    # documentation, use esb$enum as magic string
                    for enum in (field['constraints'].get('enum') or []) + (
                        field['constraints'].get('esb$enum') or []
                    ):
                        enum_list.append(f'- {enum}')

                    enumerations = (
                        f'The value of ``{field["name"]}`` '
                        'must be one of the following:'
                        f'\n\n{"\n".join(enum_list)}'
                    )

            rst.write(
                core_template.format(
                    ref_label='.. _{}:'.format(field['name']),
                    name=field['name'],
                    name_header='`' * len(field['name']),
                    data_type=f'**Data Type:** `{get_display_type(field)}`_',
                    constraints=f'*{constraints}*' if constraints else '',
                    description=decorate_links(
                        field['description'], field_names
                    ),
                    enumerations=enumerations,
                )
            )

        for data_type in data_types:
            rst.write(
                f'.. _{data_type}: {
                    data_type_reference_url_tmpl.format(data_type)
                }\n'
            )


def main():
    """Start the process of generating documentation."""
    parser = argparse.ArgumentParser(
        description='Generate rst documentation from a tableschema.',
    )
    parser.add_argument(
        'schema',
        help='Path to the tableschema JSON file.',
    )
    parser.add_argument(
        'output',
        nargs='?',
        default=None,
        help=('Path to the output rst file. Required when --section is used.'),
    )
    parser.add_argument(
        '--section',
        help=(
            'Generate docs only for fields matching this ceal$section value.'
        ),
    )
    parser.add_argument(
        '--all-sections',
        action='store_true',
        help=(
            'Generate docs for all sections defined in '
            'ceal$sections, using docPath for output paths.'
        ),
    )
    args = parser.parse_args()

    tableschema = Path(args.schema)
    if not tableschema.exists():
        return    
    # will throw if the schema is invalid, which is fine
    Schema.from_descriptor(tableschema)
    with tableschema.open() as data_file:
        data = json.loads(data_file.read())

    all_fields = data['fields']

    if args.all_sections:
        sections = data.get('ceal$sections', [])
        base = tableschema.parent
        for section in sections:
            section_fields = [
                f
                for f in all_fields
                if f.get('ceal$section') == section['name']
            ]
            output_file = base / section['docPath']
            create_docs(section_fields, output_file)
            print(f'Wrote {output_file}')

    elif args.section:
        if not args.output:
            parser.error('output path is required with --section')
        section_fields = [
            f for f in all_fields if f.get('ceal$section') == args.section
        ]
        create_docs(section_fields, Path(args.output))

    else:
        if not args.output:
            parser.error('output path is required')
        create_docs(all_fields, Path(args.output))


if __name__ == '__main__':
    main()
