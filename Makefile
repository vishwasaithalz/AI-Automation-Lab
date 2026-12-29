.PHONY: test lint run

test:
	python -m unittest discover -s tests -p "test_*.py" -v

lint:
	python -m bandit -r social content-distribution video-lab projects -ll

run:
	npm run demo
