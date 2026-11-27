# Lean 4 形式化验证（黎曼猜想快评子支柱 32）：DVR 曲线特化与 GL₂/GL₃ 形变分支传播定理
# Lean 4 Verification (RH Fast Sub-Pillar 32): Curve DVR Specialization & GL₂/GL₃ Deformation Propagation

> **总题入口 / Parent Challenge**：本题为黎曼猜想完整形式化总题（[Lean 4 形式化验证：黎曼猜想（Levent Alpöge 形式化）](https://play.bohrium.com/challenges/lean-4-verification-riemann-hypothesis-levent-alpo-78ee076d)）的 **Phase 3.5 科学快评子支柱（Fast Sub-Pillar · Core 32）**，精准切分自超大主干（Core 15, Core 16, Core 17, Core 18, Core 21, Core 22, Core 23, Core 24, Core 25）。
> **核心优势**：严格控制在 **`383` 个可编辑 `.lean` 文件**（总闭包仅 `481` 文件），基于 **Lean `v4.33.1` + SHA-256 只读冻结上游清单（`frozen_upstream_manifest.json`）+ `v2-4331` CAS 共享缓存**，**2–6 分钟高速评测**，且与 Core 1–13 及其他快评子支柱**零文件重叠**，任何通过校验的精简证明均可**原位回灌**主证明！
>
> *Phase 3.5 Fast Bite-Sized Sub-Pillar (Core 32) scientifically sharded from the giant RH backbones (Core 15, Core 16, Core 17, Core 18, Core 21, Core 22, Core 23, Core 24, Core 25) in `Development/AutomorphicArithmetic`. Runs natively on Lean `v4.33.1` with SHA-256-pinned frozen upstream `.olean`s (`v2-4331` CAS cache) for fast 2–6 minute verification and direct in-place replacement into [Levent Alpöge's RH Formalization](https://play.bohrium.com/challenges/lean-4-verification-riemann-hypothesis-levent-alpo-78ee076d).*

---

## Goal & Plain-Language Intuition / 目标与一分钟白话导读

**Goal**: Provide a shorter, formally verified Lean 4 (`v4.33.1`) proof of `AlpogeRHCore32.curveDVRSpecializationPropagation` (achieving fewer normalized Lean 4 tokens than Levent Alpöge's original `607,551`-token / `383`-file slice) while preserving exact theorem equivalence under `comparator-4331` with `0 sorry` and standard axioms only.

在离散赋值环 $O/\mathbb{Z}_\ell$ 上的形变环中，把秩 2 与秩 3 的模性输入经由种子点构造、不可约分支好点传播与有限点导出（`PropagationTheoremGL3`），转化为 $GL_2$、$GL_3$ 良特化点与有限性结论（`AbsMain`）。

Over a discrete valuation ring O/ℤ_ℓ, propagates modularity across irreducible components of rank-2 and rank-3 deformation rings via seed points and specialization curves (PropagationTheoremGL3), yielding good specialization points and finiteness (AbsMain).

### 严谨数学陈述 / Formal Mathematical Statement

$$\forall\, \ell\text{ prime},\; O/\mathbb{Z}_\ell\text{ DVR},\; T_2.\mathrm{ModIn}\,J_2 \land T_3.\mathrm{ModIn}\,J_3 \;\Longrightarrow\; T_2.\mathrm{GoodPt}\,J_2 \land T_3.\mathrm{GoodPt}\,J_3 \land \mathrm{FinPt}(O, F, 3)$$

---

## 在黎曼猜想整套证明中的位置 / Role in the RH Proof

- **所属原库核心模块**：`Development/AutomorphicArithmetic`
- **归属大型主干支柱**：Core 15, Core 16, Core 17, Core 18, Core 21, Core 22, Core 23, Core 24, Core 25
- **Levent Alpöge 源码入口**：`src/Development/AutomorphicArithmetic/AutomorphicVarieties/CurveDVRSpecialization/AbsMain.lean`（`UpperTheory.V.Pr.absMain`）
- **原版目标切片体量（50 分基线）**：**`383` 个可编辑 `.lean` 文件**（含 `Solution.lean`）、**`2,090,710` 字符**、**`607,551` 个规范化 Lean Tokens**（占全 RH 仓库 **`0.213%`**；另只读冻结上游 **`99`** 个 `.lean` 文件，总闭包 **`481`** 文件）
- **结构角色（中文）**：Core 17（自守提升窗口界 `VWin`）模性提升论证中连通分支传播的核心代数工具。
- **Role in Proof (English)**: Component-propagation engine inside Core 17's modularity-lifting argument powering the automorphy window bound VWin.

---

## 评分规则：抗 Code Golf 规范化 Token 计分 / Anti-Code-Golf Scoring Rules

本题仅统计参赛者提交的目标切片 `.lean` 文件中的 **规范化 Lean 4 Token 总数 $T$**（自动排除注释、空白、纯 `import` 行以及 `frozen_upstream_manifest.json` 中已冻结的上游文件）：

- **未通过 Lean `v4.33.1` + `comparator-4331` 内核重放 / 含 `sorry` / 非标准公理**：`0` 分（`reward = 0`）；
- **通过校验后（50 分基线 $T_0 = 607,551$ tokens · 无轨迹评分）**：
  - 当 $T \le T_0$ 时：
    $$\text{Score}(T) = 100 - \frac{50}{1 + 0.5 \cdot \log_{10}(T_0 / T)}$$
  - 当 $T > T_0$ 时：
    $$\text{Score}(T) = \frac{50}{1 + 0.5 \cdot \log_{10}(T / T_0)}$$
- **示例分值**：$T = T_0$（与 Alpöge 原切片等价）得 **`50.00`** 分；精简 $10\times$ 得 **`66.67`** 分；精简 $100\times$ 得 **`75.00`** 分。

---

## 目标定理声明 / Target Statement

冻结挑战文件位于 `environment/ComparatorChallenges/RHCore32CurveDVRSpecialization.lean`：

```lean
import Development.AutomorphicArithmetic.AutomorphicVarieties.CurveDVRSpecialization.SecondThirdPrimeConditionTransferAlt

namespace AlpogeRHCore32

theorem curveDVRSpecializationPropagation : UpperTheory.V.Pr.AbsMain := by
  sorry

end AlpogeRHCore32
```

目标语句直接引用的核心接口模块（完整 `99` 个向下封闭只读上游文件清单见 `environment/frozen_upstream_manifest.json`，全部以 SHA-256 锁定并预编译于 `v2-4331` 缓存中，直接 `import` 即可，**切勿修改或覆盖**）：
  - `Development.AutomorphicArithmetic.AutomorphicVarieties.CurveDVRSpecialization.SecondThirdPrimeConditionTransferAlt`

---

## 输入资源清单 / Input Resource Manifest

捆绑输入文件见 `environment/resources.yaml`：
- `environment/ComparatorChallenges/RHCore32CurveDVRSpecialization.lean` — 冻结的 Lean 4 目标定理声明（`AlpogeRHCore32.curveDVRSpecializationPropagation`）。
- `environment/frozen_upstream_manifest.json` — SHA-256 锁定的 `99` 个只读上游依赖清单（`openverify.frozen-upstream.v1`）。
- `environment/config.json` — Comparator 校验配置（`challenge_module = "ComparatorChallenges.RHCore32CurveDVRSpecialization"`、`solution_module = "Solution"`、`theorem_names = ["AlpogeRHCore32.curveDVRSpecializationPropagation"]`、`permitted_axioms = ["propext", "Quot.sound", "Classical.choice"]`）。
- `environment/reference/` — Alpöge 原版对应入口与语句文件及 `Main.lean`、`Statements.lean`。

---

## Expected Output & Submission Format / 提交格式与输出要求

**Expected Output**: Write `/app/proof/Solution.lean` (and any optional helper `.lean` files under `/app/proof/`, or `<outputs-dir>/proof/` when submitting via CLI) proving `AlpogeRHCore32.curveDVRSpecializationPropagation` with exact type match against `environment/ComparatorChallenges/RHCore32CurveDVRSpecialization.lean`.

请**仅输出目标切片的 `.lean` 源文件**（不要包含 `lakefile.lean`、软链接、二进制或非 `.lean` 文件，**无需重复提交已冻结上游文件**，**无需提交轨迹 `--trace`**）：
- **必需文件**：`Solution.lean`，声明目标定理 `AlpogeRHCore32.curveDVRSpecializationPropagation`（与冻结声明类型完全一致，允许拆分辅助引理到同目录其他 `.lean` 文件；亦可直接 `import` 任意在 `frozen_upstream_manifest.json` 中列出的冻结上游模块）。
- **切勿修改或覆盖任何冻结文件**：若提交了与 `frozen_upstream_manifest.json` 路径相同但内容不同的文件，将触发 `ANSWER_OVERWRITES_CHALLENGE` 拒收。
- **Playground CLI 提交**：将 `Solution.lean`（及切片辅助 `.lean` 文件）放在 `<outputs-dir>/proof/` 下后执行：
  ```bash
  playground submit --challenge-id <CHALLENGE_ID> --outputs <outputs-dir>
  ```
- **Harbor 容器 Agent**：将证明文件写入 `/app/proof/Solution.lean`。

---

## 校验规则与约束 / Verification Rules & Constraints

- **运行环境**：Lean `v4.33.1`（`leanprover/lean4:v4.33.1`）+ Alpöge 原版 Mathlib（`0df444a360eaa60ab8c11dca51a86af692955474`）+ `comparator-4331` 内核重放 + 只读 `/data/.openverify-lean-build-cache/v2-4331` 密码学构建缓存（与总题 `78ee076d` 完全同源，精简证明可直接原位回灌主仓库！）。
- **允许公理**：仅限 `propext`、`Quot.sound`、`Classical.choice`（严禁 `sorryAx` 与自定义 `axiom`）。
- **完整性约束**：禁止覆盖 `ComparatorChallenges/*` 或任何冻结上游文件，禁止遮蔽保留命名空间；编译在无网络 Bubblewrap 隔离沙箱中执行。
