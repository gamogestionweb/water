.PHONY: all manuscript notebooks test clean

all: manuscript notebooks

manuscript:
	cd manuscript && latexmk -pdf -interaction=nonstopmode main.tex

notebooks:
	jupyter nbconvert --execute --to notebook --inplace notebooks/**/*.ipynb

test:
	pytest src/tests/ -v

clean:
	cd manuscript && latexmk -C
	find notebooks -name '*.nbconvert.ipynb' -delete
	find . -type d -name __pycache__ -exec rm -rf {} +

figures:
	jupyter nbconvert --execute --to notebook --inplace notebooks/06-cross-scale-synthesis/*.ipynb
