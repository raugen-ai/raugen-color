raugen-color/install: ## Color: install
	@python3 -m venv $(PWD)/modules/raugen-color/.venv
	@$(PWD)/modules/raugen-color/.venv/bin/pip install -r $(PWD)/modules/raugen-color/requirements.txt
	@$(PWD)/modules/raugen-color/.venv/bin/pip install -e $(PWD)/modules/raugen-color

raugen-color/test: ## Color: test
	@cd $(PWD)/modules/raugen-color && QT_QPA_PLATFORM=offscreen .venv/bin/pytest

raugen-color/run: ## Color: run
	@cd $(PWD)/modules/raugen-color && .venv/bin/python -m raugen_color

raugen-color/package: ## Color: build the package for this system
	@cd $(PWD)/modules/raugen-color && .venv/bin/pip install -e ".[pack]" && .venv/bin/python packaging/build.py
