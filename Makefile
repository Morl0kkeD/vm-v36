.PHONY: install test lint clean

install:
	python -m pip install -r requirements.txt
	python -m pip install -e .

test:
	python -m pytest -v

lint:
	python -m flake8 src tests --max-line-length=80 --max-complexity=10

clean:
	python -c "import shutil; from pathlib import Path; [shutil.rmtree(p, ignore_errors=True) for p in (Path('.pytest_cache'), Path('build'), Path('dist'))]"
