run:
	.venv/bin/python HomeMatch.py

.venv: .venv/bin/activate
	python3 -m venv .venv

reqs: .venv requirements.txt
	.venv/bin/pip install -r requirements.txt

./venv/bin/pur: .venv
	.venv/bin/pip install pur

update-reqs: ./venv/bin/pur
	.venv/bin/pur
	@echo "Run 'make reqs' to install updated requirements."