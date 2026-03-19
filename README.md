# CEAL data standard

## About the project

## Documentation

### Prequisites
The documentation is built with [Sphinx](https://www.sphinx-doc.org/en/master/) and requires execution of a simple [python](https://www.python.org/) script. Packages are maintained with [uv](https://docs.astral.sh/uv/), which you can install via one of the methods mentioned on the [installation page](https://docs.astral.sh/uv/getting-started/installation/).

### Build
Navigate to the project directory (assuming you're not already there) and install the required libraries.

```sh
cd /path/to/CEAL-data-standardization
uv sync
```

If you've made changes to the specification, regenerate all section documentation at once:

```sh
uv run python tableschema_docs_parser.py tableschema.json --all-sections
```

Or regenerate a single section:

```sh
uv run python tableschema_docs_parser.py tableschema.json OUTPUT_PATH --section SECTION_NAME
```

Where `SECTION_NAME` is one of: `recurring`, `comms_conferences`, `finances`, `org_structure`, `staffing_leadership` and `OUTPUT_PATH` is the path to write the `.rst.part` file.

After executing the above (or assuming you haven't made changes), navigate to the `docs` folder and run the following commands:

```sh
uv run --managed-python --group docs sphinx-build -b html source build
uv run python -m http.server --directory build
```

Open a browser and connect to [http://localhost:8000](http://localhost:8000) and you should see the documentation.

### Contributing
Before checking in any code, all changes to the Table Schema files must validate and the code must be checked and formatted according to the [ruff](https://docs.astral.sh/ruff/) rulesets.

#### Validate schemas and data validations
Run the following command and fix any errors:

```sh
uv run --group dev python validate_schemas.py --test-data
```

#### Check and format code
Run the following commands and fix any errors:

```sh
uv run ruff check --fix
uv run ruff format
```