serve:            # the page on http://localhost:8031
	python3 -m http.server 8031 --directory web
test:             # needs Node 20 or newer, and Python 3
	node --test tests/*.test.mjs
	python3 tests/test_original.py
.PHONY: serve test
