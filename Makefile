PY=python3
japan:
	cd scripts && $(PY) wd_japan.py && $(PY) osm_japan.py && $(PY) merge_japan.py && $(PY) wikipedia_ja.py && $(PY) docs_japan.py
world:
	cd scripts && $(PY) wd_world.py && $(PY) wd_deities.py && $(PY) deities_post.py
manifest:
	cd scripts && $(PY) manifest.py
all: japan world manifest
.PHONY: japan world manifest all
