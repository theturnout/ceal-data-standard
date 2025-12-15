"""Validate schemas and test data."""

import os
import sys
import argparse

from frictionless import Schema, Resource, validate
from pathlib import Path

DEFAULT_SCHEMA_FILES = [
    'tableschema.json',
    'tableschema_comms_conferences.json',
    'tableschema_finances.json',
    'tableschema_org_structure.json',
    'tableschema_recurring.json',
]


def test_schema_data(base: Path, all_valid: bool) -> bool:
    """
    Validate CSV test data files against their corresponding schemas.
    This function searches for CSV files in the 'test/data' directory under
    the given base path.

    For each CSV file, it determines the appropriate schema based on the file
    name prefix, loads the schema, and validates the CSV file against it. The
    function expects test files to be named with either '_valid' or '_invalid'
    in their names to indicate the expected validation outcome.
    Positional arguments:
        base (Path) -- The base directory containing the 'test/data' directory
            and schema files.
        all_valid (bool) -- The current status of the validity flag
    Returns:
        bool -- True if all test files validate as expected (valid files pass,
            invalid files fail), False otherwise.
    Side Effects:
        Prints the validation status of each test file to the console.
    """
    test_data_dir = base / 'test' / 'data'
    # Map schema base names to schema file
    schema_map = {Path(f).stem: base / f for f in DEFAULT_SCHEMA_FILES}

    print('\n--- Test Data Validation ---')
    for csv_file in sorted(test_data_dir.glob('*.csv')):
        # Determine schema by prefix
        schema_stem, separator, suffix = csv_file.name.rpartition('_')
        schema_path = schema_map.get(csv_file.name.rpartition('_')[0], Path())
        if csv_file.name.startswith(schema_stem):
            print(
                f'Testing {csv_file.name} against {schema_path.name} ...',
                end=' ',
            )
            try:
                schema = Schema.from_descriptor(
                    str(schema_path.relative_to(base))
                )
                resource = Resource(
                    path=str(csv_file.relative_to(base)), schema=schema
                )

                report = resource.validate()
                is_valid = report.valid
                # Print result
                if '_valid' in csv_file.name:
                    if is_valid:
                        print('VALID (as expected)')
                    else:
                        print('INVALID (unexpected)')
                        all_valid = False
                elif '_invalid' in csv_file.name:
                    if not is_valid:
                        print('INVALID (as expected)')
                    else:
                        print('VALID (unexpected)', report)
                        all_valid = False
                else:
                    print('Unknown test type')
            except Exception as e:
                print(f'ERROR: {e}')
                all_valid = False

        else:
            print(f'No schema found for {csv_file.name}')
            all_valid = False

    return all_valid


def main():
    """
    Validate Frictionless Table Schema JSON files and
    their associated test datasets.

    This script provides the following functionality:
    - Validates one or more Frictionless Table Schema JSON files for
      correctness.
    - Optionally, validates CSV test data files (expected valid and invalid
      cases) against their respective schemas.
    Command-line Arguments:
        schemas (positional, optional): List of schema files to validate. If
            not provided, all known schemas (DEFAULT_SCHEMA_FILES) are
            validated.
        --test-data (flag): If set, validates all CSV files in 'test/data/'
            directory against their corresponding schemas. Files ending with
            '_valid.csv' are expected to be valid, and those ending with
            '_invalid.csv' are expected to be invalid.
    Behavior:
    - Changes the working directory to the script's location to ensure relative
      paths are resolved correctly.
    - Prints validation results for each schema and test data file.
    - Exits with status code 1 if any validation fails.
    Dependencies:
    - Requires the Frictionless library (Schema, Resource, validate).
    - Assumes DEFAULT_SCHEMA_FILES is defined elsewhere in the script
      or module.
    """
    parser = argparse.ArgumentParser(
        description=(
            'Validate Frictionless Table Schema JSON files and test datasets.'
        )
    )

    parser.add_argument(
        'schemas',
        nargs='*',
        help='List of schema files to validate (default: all known schemas)',
        default=None,
    )

    parser.add_argument(
        '--test-data',
        action='store_true',
        help=(
            'Validate all test/data/*_valid.csv and *_invalid.csv files '
            'against their respective schemas.'
        ),
    )

    args = parser.parse_args()

    base = Path(__file__).parent.resolve()
    # Ensure working directory is script's directory for safe relative paths
    os.chdir(base)
    schema_files = args.schemas if args.schemas else DEFAULT_SCHEMA_FILES
    all_valid = True

    # Schema validation
    for schema_file in schema_files:
        report = ''
        schema_path = base / schema_file
        print(f'Validating {schema_file} ...', end=' ')
        report = validate(str(schema_path))

        if report.stats.get('errors') > 0:
            print(
                f'INVALID: {
                    "\n".join([task.error.message for task in report.tasks])
                }'
            )
            all_valid = False

        print('VALID')

    # Test data validation
    if args.test_data:
        all_valid = test_schema_data(base, all_valid)

    if not all_valid:
        sys.exit(1)


if __name__ == '__main__':
    main()
