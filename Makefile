# every target runs from the repo root.  `make help` lists them.  Figures that read only results/summary work straight after cloning;
# the rest need results/raw/ (unzip release_assets/raw_runs.zip at the repo root first).
PY ?= python
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
.PHONY: help all smoke test fig-regime-map fig-wallclock fig-crossover fig-c3 fig-warmstart fig-designs fig-why fig-feasibility c1 numbers review
help:
	@grep -E '^[a-z0-9-]+:' Makefile | sed 's/:.*//' | tr '\n' ' '; echo
smoke:
	$(PY) scripts/run_benchmark.py --regime easy_mj --budget 20 --seed-list 0 --methods random,nsga2_p20,gp_bo,sa_nsga2,pymoo_tuned,botorch_nehvi_q1 --workers 1 --out results/smoke
test:
	$(PY) -m pytest -q -m "not slow"
fig-regime-map:      ; $(PY) scripts/final_figures.py regime_map
fig-wallclock:       ; $(PY) scripts/final_figures.py wallclock
fig-c3:              ; $(PY) scripts/final_figures.py c3
fig-warmstart:       ; $(PY) scripts/final_figures.py warmstart
fig-crossover:       ; $(PY) scripts/c1_crossover.py
fig-designs:         ; $(PY) scripts/design_fig.py
fig-why:             ; $(PY) scripts/why_fig.py
fig-feasibility:     ; $(PY) scripts/feas_report.py
c1:                  ; $(PY) scripts/c1_analysis.py
review:
	$(PY) scripts/review_metrics.py && $(PY) scripts/review_gripper_noise.py && $(PY) scripts/review_gripper_noisefree.py && $(PY) scripts/review_c3_joint.py && $(PY) scripts/review_c3_conformal.py && $(PY) scripts/review_checks_md.py
numbers:             ; $(PY) scripts/final_numbers.py
all: c1 fig-crossover fig-regime-map fig-wallclock fig-c3 fig-warmstart fig-designs fig-why fig-feasibility review numbers
