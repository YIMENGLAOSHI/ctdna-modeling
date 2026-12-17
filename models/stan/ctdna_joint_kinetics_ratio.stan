// Phase 4 joint two-clone ctDNA kinetics model: identifiable ratio parameterization.
//
// Corrections frozen for the 2026-12-17 compact rerun:
//  * delta_S is fixed to 1 (shedding/amplification weight is absorbed into A_S0).
//  * q0 = A_R0 / A_S0 is estimated directly instead of separately estimating
//    beta_RS and TF0_R in a product-degenerate parameterization.
//  * Clone identity z_j is constant over all time points.  Each locus accumulates
//    all time-specific log-likelihoods for R and S, then performs ONE
//    log_sum_exp marginalization.  Per-timepoint mixture is intentionally wrong.
//  * Censoring uses the observation-specific censor_upper[j,t] supplied by the
//    generator; heterozygous VAF probability is capped at 0.5.
//  * Fragmentomics likelihood is present but defaults to disabled in the driver.

functions {
  real safe_clone_tf(real a0, real rate, real hours) {
    real log_a;
    if (a0 <= 0) {
      return 1e-12;
    }
    log_a = log(a0) + rate * hours;
    if (log_a > log(0.999999)) {
      return 0.999999;
    }
    if (log_a < log(1e-12)) {
      return 1e-12;
    }
    return exp(log_a);
  }
}

data {
  int<lower=1> T;
  array[T] real hours;
  int<lower=1> J;
  array[J, T] int<lower=0> D;
  array[J, T] int<lower=0> Y;
  array[J, T] int<lower=0, upper=1> cens;
  array[J, T] int<lower=0> censor_upper;

  // Per-locus Beta prior parameters for technical/background error.
  vector<lower=0>[J] alpha_tech;
  vector<lower=0>[J] beta_tech;

  // Optional fragmentomics likelihood; the compact SBC grid sets this to 0.
  int<lower=0, upper=1> use_frag_lik;
  array[T] real tf_frag_obs;
  array[T] real<lower=0> tf_frag_se;
}

parameters {
  real<lower=0, upper=1> A_S0;
  real log_q0;
  real r_S;
  real<lower=0> d_r;
  real<lower=0, upper=1> pi;
  vector<lower=0, upper=1>[J] eps_tech;
}

transformed parameters {
  real A_R0 = A_S0 * exp(log_q0);
  real r_R = r_S + d_r;
  vector<lower=0, upper=1>[T] A_S_t;
  vector<lower=0, upper=1>[T] A_R_t;
  vector<lower=0>[T] q_t;

  for (t in 1:T) {
    A_S_t[t] = safe_clone_tf(A_S0, r_S, hours[t]);
    A_R_t[t] = safe_clone_tf(A_R0, r_R, hours[t]);
    q_t[t] = exp(log_q0 + d_r * hours[t]);
  }
}

model {
  A_S0 ~ beta(1.5, 20.0);
  log_q0 ~ normal(0.0, 0.75);
  r_S ~ normal(-0.05, 0.10);
  d_r ~ normal(0.10, 0.1414213562373095) T[0.0, ];
  pi ~ beta(1.0, 1.0);
  eps_tech ~ beta(alpha_tech, beta_tech);

  for (j in 1:J) {
    vector[T] ll_R;
    vector[T] ll_S;
    for (t in 1:T) {
      real p_R = fmin(0.5, 0.5 * A_R_t[t] + eps_tech[j]);
      real p_S = fmin(0.5, 0.5 * A_S_t[t] + eps_tech[j]);
      if (cens[j, t] == 1) {
        ll_R[t] = binomial_lcdf(censor_upper[j, t] | D[j, t], p_R);
        ll_S[t] = binomial_lcdf(censor_upper[j, t] | D[j, t], p_S);
      } else {
        ll_R[t] = binomial_lpmf(Y[j, t] | D[j, t], p_R);
        ll_S[t] = binomial_lpmf(Y[j, t] | D[j, t], p_S);
      }
    }
    // One latent clone identity for the entire locus trajectory.
    target += log_sum_exp(log(pi) + sum(ll_R),
                          log1m(pi) + sum(ll_S));
  }

  if (use_frag_lik == 1) {
    for (t in 1:T) {
      target += normal_lpdf(tf_frag_obs[t]
                            | pi * A_R_t[t] + (1.0 - pi) * A_S_t[t],
                            tf_frag_se[t]);
    }
  }
}

generated quantities {
  real q0 = exp(log_q0);
  real log_A_S0 = log(A_S0);
  real log_A_R0 = log(A_R0);
}
