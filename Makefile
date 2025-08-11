run:
	.venv/bin/python HomeMatch.py

.venv/bin/pip:
	python3 -m venv .venv

reqs: requirements.txt
	.venv/bin/pip install -r requirements.txt

.venv/bin/pur: .venv/bin/pip
	.venv/bin/pip install pur

update-reqs: .venv/bin/pur
	.venv/bin/pur -f -r requirements.txt
	@echo "Run 'make reqs' to install updated requirements."