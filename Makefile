.PHONY: install run dev clean

install:
	python3 -m venv venv
	venv/bin/pip install -r requirements.txt

run:
	. venv/bin/activate && python3 -m flask --app app.app run --port 5000

dev:
	. venv/bin/activate && python3 -m flask --app app.app run --debug --port 5000

clean:
	rm -rf venv
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -f clinic.db
