# LLM warm start (EXPLORATORY, n=3 reps per cell; mean ± 95% t-CI, df=2; HV at ref 1.1)

Start = the model's round-1 `*_named` designs vs the shared LHS start (C1 headline seeds 0-2); paired diff = LLM − LHS, same seed.


## easy_mj — botorch_nehvi_q1

| start | HV@20 | HV@50 | HV@100 | HV@200 |
|---|---|---|---|---|
| LHS (C1) | 0.737 ± 0.031 | 0.937 ± 0.017 | 0.972 ± 0.028 | 1.006 ± 0.007 |
| claude | 0.848 ± 0.204 | 0.952 ± 0.046 | 0.990 ± 0.016 | 1.009 ± 0.006 |
| gpt | 0.685 ± 0.210 | 0.940 ± 0.026 | 0.976 ± 0.009 | 1.010 ± 0.006 |
| gemini | 0.922 ± 0.065 | 0.960 ± 0.025 | 0.985 ± 0.021 | 1.012 ± 0.002 |

Paired HV difference (LLM − LHS):

| model | Δ@20 | Δ@50 | Δ@100 | Δ@200 | reps Δ>0 @200 |
|---|---|---|---|---|---|
| claude | 0.111 ± 0.182 | 0.015 ± 0.057 | 0.018 ± 0.018 | 0.003 ± 0.010 | 2/3 |
| gpt | -0.052 ± 0.209 | 0.003 ± 0.025 | 0.004 ± 0.022 | 0.003 ± 0.013 | 2/3 |
| gemini | 0.185 ± 0.066 | 0.023 ± 0.031 | 0.013 ± 0.049 | 0.005 ± 0.006 | 3/3 |

Simulations saved (LHS sims needed to match the LLM run's HV at b sims, minus b; negative = LLM start behind; ≥ = censored at 200):

| model | saved@20 | saved@50 | saved@100 |
|---|---|---|---|
| claude | 10 ± 23 | 19 ± 62 | 34 ± 27 |
| gpt | -8 ± 21 | 4 ± 20 | 11 ± 19 |
| gemini | 25 ± 27 | 24 ± 48 | 25 ± 34 |

## easy_mj — sa_nsga2

| start | HV@20 | HV@50 | HV@100 | HV@200 |
|---|---|---|---|---|
| LHS (C1) | 0.737 ± 0.031 | 0.907 ± 0.031 | 0.953 ± 0.022 | 0.992 ± 0.013 |
| claude | 0.848 ± 0.204 | 0.933 ± 0.020 | 0.962 ± 0.018 | 0.986 ± 0.034 |
| gpt | 0.685 ± 0.210 | 0.924 ± 0.047 | 0.964 ± 0.015 | 0.992 ± 0.016 |
| gemini | 0.922 ± 0.065 | 0.946 ± 0.039 | 0.976 ± 0.044 | 0.999 ± 0.014 |

Paired HV difference (LLM − LHS):

| model | Δ@20 | Δ@50 | Δ@100 | Δ@200 | reps Δ>0 @200 |
|---|---|---|---|---|---|
| claude | 0.111 ± 0.182 | 0.026 ± 0.046 | 0.009 ± 0.008 | -0.005 ± 0.036 | 1/3 |
| gpt | -0.052 ± 0.209 | 0.017 ± 0.076 | 0.011 ± 0.035 | 0.000 ± 0.015 | 1/3 |
| gemini | 0.185 ± 0.066 | 0.039 ± 0.040 | 0.023 ± 0.060 | 0.007 ± 0.014 | 3/3 |

Simulations saved (LHS sims needed to match the LLM run's HV at b sims, minus b; negative = LLM start behind; ≥ = censored at 200):

| model | saved@20 | saved@50 | saved@100 |
|---|---|---|---|
| claude | 18 ± 38 | 14 ± 25 | 20 ± 47 |
| gpt | -8 ± 21 | 8 ± 19 | 24 ± 36 |
| gemini | 40 ± 36 | 38 ± 76 | ≥53 ± 107 (1/3 censored) |

## medium_mj — sa_nsga2

| start | HV@20 | HV@50 | HV@100 | HV@200 |
|---|---|---|---|---|
| LHS (C1) | 0.622 ± 0.111 | 0.744 ± 0.071 | 0.797 ± 0.083 | 0.836 ± 0.104 |
| claude | 0.795 ± 0.016 | 0.836 ± 0.052 | 0.855 ± 0.049 | 0.882 ± 0.046 |
| gpt | 0.765 ± 0.073 | 0.844 ± 0.059 | 0.866 ± 0.047 | 0.889 ± 0.047 |
| gemini | 0.766 ± 0.021 | 0.839 ± 0.031 | 0.867 ± 0.034 | 0.888 ± 0.020 |

Paired HV difference (LLM − LHS):

| model | Δ@20 | Δ@50 | Δ@100 | Δ@200 | reps Δ>0 @200 |
|---|---|---|---|---|---|
| claude | 0.173 ± 0.107 | 0.092 ± 0.112 | 0.058 ± 0.132 | 0.047 ± 0.149 | 3/3 |
| gpt | 0.143 ± 0.176 | 0.100 ± 0.101 | 0.069 ± 0.108 | 0.053 ± 0.117 | 3/3 |
| gemini | 0.144 ± 0.117 | 0.096 ± 0.102 | 0.070 ± 0.069 | 0.052 ± 0.086 | 3/3 |

Simulations saved (LHS sims needed to match the LLM run's HV at b sims, minus b; negative = LLM start behind; ≥ = censored at 200):

| model | saved@20 | saved@50 | saved@100 |
|---|---|---|---|
| claude | 73 ± 28 | ≥122 ± 99 (1/3 censored) | ≥100 ± 0 (3/3 censored) |
| gpt | 49 ± 70 | ≥129 ± 89 (2/3 censored) | ≥100 ± 0 (3/3 censored) |
| gemini | 42 ± 13 | ≥137 ± 57 (2/3 censored) | ≥100 ± 0 (3/3 censored) |
