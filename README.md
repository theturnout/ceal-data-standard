# CEAL data standard


## About the project 


## Documentation

### Prequisites
The documentation is built with [Sphinx](https://www.sphinx-doc.org/en/master/) and requires execution of a simple [python](https://www.python.org/) script. Packages are maintained with [pipenv](https://pypi.org/project/pipenv/), which can be installed with [pip](https://pypi.org/project/pip/).


### Build
Navigate to the project directory (assuming you're not already there) and install the required libraries.

```sh
cd /path/to/CEAL-data-standardization
pipenv install
```

If you've made changes to the specification, do the following:

```sh
pipenv run python tableschema_docs_parser.py sys.argv[1] sys.argv[2]
```

Where `sys.argv[1]` is the file name for the tableschema.json file and `sys.argv[2]` is the path to write out the rst.part file.



After executing the above (or assuming you haven't made changes), navigate to the `docs` folder and run the following commands:

```sh
sphinx-build -b html source build
python -m http.server --directory build
```

Open a browser and connect to [http://localhost:8000](http://localhost:8000) and you should see the documentation.
