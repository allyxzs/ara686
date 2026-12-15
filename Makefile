.PHONY: build test demo grafico serve assets check clean

build:
	python3 -m compileall -q src bin/ara686

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara686 demo

grafico:
	./bin/ara686 grafico assets/grafico.svg

serve:
	./bin/ara686 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara686 demo > /dev/null
	./bin/ara686 analisar exemplo/atalhos.json > /dev/null
	./bin/ara686 grafico /tmp/grafico-686.svg
	diff assets/grafico.svg /tmp/grafico-686.svg

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
