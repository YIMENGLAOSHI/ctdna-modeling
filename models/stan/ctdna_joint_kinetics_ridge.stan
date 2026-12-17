// Phase 4 ridge/probe model: deliberately retains the product-degenerate
// parameterization TF0_R * beta_RS.  It is used only to demonstrate and audit
// posterior ridge behavior; the primary inference model is the ratio model.
//
// Same latent-identity, censoring, VAF-cap and fragment-switch corrections as
// ctdna_joint_kinetics_ratio.stan.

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

  vector<lower=0>[J] alpha_tech;
  vector<lower=0>[J] beta_tech;

  int<lower=0, upper=1> use_frag_lik;
  array[T] real tf_frag_obs;
  array[T] real<lower=0> tf_frag_se;
}

parameters {
  real<lower=0, upper=1> TF0_S;
  real<lower=0, upper=1> TF0_R;
  real<lower=0> beta_RS;
  real r_S;
  real<lower=0> d_r;
  real<lower=0, upper=1> pi;
  vector<lower=0, upper=1>[J] eps_tech;
}

transformed parameters {
  real r_R = r_S + d_r;
  real A_R0 = beta_RS * TF0_R;
  vector<lower=0, upper=1>[T] A_S_t;
  vector<lower=0, upper=1>[T] A_R_t;
  vector<lower=0>[T] q_t;

  for (t in 1:T) {
    A_S_t[t] = safe_clone_tf(TF0_S, r_S, hours[t]);
    A_R_t[t] = safe_clone_tf(A_R0, r_R, hours[t]);
    q_t[t] = (beta_RS * TF0_R / TF0_S) * exp(d_r * hours[t]);
  }
}

model {
  TF0_S ~ beta(1.5, 20.0);
  TF0_R ~ beta(1.0, 50.0);
  beta_RS ~ lognormal(0.0, 0.75);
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
  real q0 = beta_RS * TF0_R / TF0_S;
  real log_beta_RS = log(beta_RS);
  real log_TF0_R = log(TF0_R);
  real log_TF0_S = log(TF0_S);
  real log_q0 = log(q0);
}
