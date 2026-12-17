// two_clone_diagnostic_v2.stan
// 第三阶段 Stan 诊断专用（新文件，不替换附件原件）。
//
// 目的：在**充分的合成黄金设计**上验证「两克隆释放—清除」最小模型可以被
// 有效采样并恢复真值，从而把原 two_clone_ctdna.stan 的失败定位为
// 模型写法/先验/参数化 + 设计信息量问题，而非 CmdStan 工具链问题。
//
// 设计（与 methods/phase3/identifiability_experiment.py 的 S3 同构）：
//   - t=0 为释放切换点，术后两源释放均降到 0（扰动），此后
//     C_c(t) = Q * exp(-k t)，Q=(rS+rR)/k 为术前准稳态总浓度；
//   - 浓度通道 lognormal，sigma_log 由数据给定（合成实验设 0.15）；
//   - 标记计数 binomial：alt ~ Binomial(depth, TF(t)*(gS*(1-fR)+gR*fR))，
//     TF(t)=C_tot(t)/(C_tot(t)+C_normal)；
//   - 三参数 (k, rS, rR) 全部有正当先验（对照原模型 4 个无先验尺度参数）。
//
// 适用边界：该模型只在有衰减扰动 + 多点浓度 + 克隆私有标记时可辨识；
// 对真实 4 行/2 采样日结构不适用（见第三阶段报告与 S2 实验）。

data {
  int<lower=1> N_t;
  vector<lower=0>[N_t] t_h;              // 术后时间（小时）
  array[N_t] real<lower=0> conc_obs;     // 总 cfDNA 浓度观测
  real<lower=0> sigma_log_conc;
  int<lower=1> N_m;                      // 标记计数条数
  array[N_m] int<lower=1> t_idx;         // 对应浓度时间点的 1-based 下标
  array[N_m] real<lower=0, upper=1> gS;  // S 克隆等位剂量（0 或 0.5）
  array[N_m] real<lower=0, upper=1> gR;
  array[N_m] int<lower=0> alt;
  array[N_m] int<lower=1> depth;
  real<lower=0> normal_conc;              // 正常 cfDNA 背景浓度（已知）
}

parameters {
  real<lower=0> k;
  real<lower=0> rS;
  real<lower=0> rR;
}

transformed parameters {
  real<lower=0> Q = (rS + rR) / k;
  vector<lower=0>[N_t] conc;
  real<lower=0, upper=1> fR = rR / (rS + rR);
  vector<lower=0, upper=1>[N_m] p;
  for (i in 1:N_t) {
    conc[i] = Q * exp(-k * t_h[i]);
  }
  for (m in 1:N_m) {
    real tf = conc[t_idx[m]] / (conc[t_idx[m]] + normal_conc);
    p[m] = tf * (gS[m] * (1.0 - fR) + gR[m] * fR);
  }
}

model {
  // 完整、正当的先验（M2 文献口径 k≈0.35/h；r 用宽 lognormal）
  k  ~ lognormal(log(0.35), 0.5);
  rS ~ lognormal(log(24.5), 1.0);
  rR ~ lognormal(log(10.5), 1.0);

  conc_obs ~ lognormal(log(conc), sigma_log_conc);
  alt ~ binomial(depth, p);
}

generated quantities {
  real ratio_RS = rR / rS;
  real half_life_h = log(2.0) / k;
  vector[N_t] conc_pred = conc;
}
