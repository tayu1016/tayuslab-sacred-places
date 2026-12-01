PY=python3
japan:
	cd scripts && $(PY) wd_japan.py && $(PY) osm_japan.py && $(PY) merge_japan.py && $(PY) wikipedia_ja.py
all: japan
.PHONY: japan all
