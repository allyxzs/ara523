.PHONY: test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara523 demo

grafico:
	./bin/ara523 grafico assets/grafico.svg

serve:
	./bin/ara523 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara523 demo > /dev/null
	./bin/ara523 grafico /tmp/grafico-523.svg
	diff assets/grafico.svg /tmp/grafico-523.svg

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
