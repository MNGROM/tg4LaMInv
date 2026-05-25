# LaM4Inv Prompt 对比：原版 vs 优化版

提示：`{...}` 表示模板变量，运行时填入实际值。

---

## promptType=0：初始生成

### 原版

```
Print loop invariants as valid C assertions that help prove the assertion.
In order to get a correct answer, You may want to consider both the situation of not entering the loop and the situation of jumping out of the loop.
If some of the preconditions are also loop invariant, you need to add them to your answer as well.
Use '&&' or '||' if necessary. Don't explain. Your answer should be 'assert(...);'
```

### 优化版

```
Analyze this C program and propose 2-5 loop invariants that collectively help prove the final assertion.

A correct loop invariant must satisfy ALL of:
1. Reachable: implied by the precondition before the loop starts
2. Inductive: preserved by the loop body (if true before one iteration, still true after)
3. Sufficient: together with the loop exit condition, implies the final assertion

First think step by step about what relationships between variables stay constant or bounded during the loop. Then output each invariant as a separate assert statement.

Output format (one per line, no explanation):
assert(...);
```

### 主要改进

| 原版 | 优化版 |
|------|--------|
| 一句话带过 | 拆解三步：可达、归纳、充分 |
| "考虑不进入和跳出" | 明确要求先推理变量关系再写断言 |
| 只说"用 && 和 || 连接" | 要求输出多个独立的 assert 语句 |

---

## promptType=1：p 类修正（太强，不可达）

### 原版

```
Print loop invariants as valid C assertions that help prove the assertion.
Your previous answer '{prev}'is too strict and not reachable.
The Reachability of the loop invariant means that the loop invariant I can be derived based on the pre-condition P, i.e. P => I.
The following is a counterexample given by z3: {ce}.
In order to get a correct answer, You may want to consider the initial situation where the program won't enter the loop.
Use '&&' or '||' if necessary. Don't explain. Your answer should be 'assert(...);'
```

### 优化版

```
Your invariant '{prev}' FAILED the reachability check:
it does NOT hold at the initial program state, before the loop even starts.

Z3 found this counterexample: {ce}
This means the precondition DOES hold here, but your invariant doesn't.

TO FIX: WEAKEN the invariant. Remove or relax conditions that are too strict.
- Check: did you assume relationships between variables that don't exist before the loop?
- If the loop hasn't run yet, what minimal facts are guaranteed by the precondition alone?

Output the corrected invariant as a C assertion.
Output format: assert(...);
```

### 主要改进

| 原版 | 优化版 |
|------|--------|
| 用数学符号 P => I 解释 | "循环还没开始，你的条件就不成立"（大白话） |
| CE 只是附在末尾 | CE 作为核心诊断信息，放在前面 |
| "考虑不进入循环的情况" | "检查：前置条件能保证哪些最小事实？" |
| 无修正方向 | 明确说"放宽"、给出两个自查问题 |

---

## promptType=2：n 类修正（太弱，推不出）

### 原版

```
Print loop invariants as valid C assertions that help prove the assertion.
Your previous answer '{prev}'is too weak and not provable.
The Provability of the loop invariant means that after unsatisfying loop condition B, we can prove the post-condition Q, i.e. (I AND NOT B) => Q.
The following is a counterexample given by z3: {ce}.
In order to get a correct answer, you may want to consider the special case of the program executing to the end of the loop. If some of the preconditions are also loop invariant, you need to add them to your answer as well.
Use '&&' or '||' if necessary. Don't explain. Your answer should be 'assert(...);'
```

### 优化版

```
Your invariant '{prev}' FAILED the sufficiency check:
the loop has ended, your invariant holds, but the final assertion still cannot be proved.

Z3 found this counterexample: {ce}
That is: all variables satisfy your invariant, the loop is done, yet the assertion is violated.

TO FIX: STRENGTHEN the invariant. Add more conditions that:
- Track bounds or relationships that accumulate during loop execution
- Capture "how far" the loop has progressed
- Include preconditions that remain valid throughout the loop

Output the corrected invariant as a C assertion.
Output format: assert(...);
```

### 主要改进

| 原版 | 优化版 |
|------|--------|
| (I ∧ ¬B) ⇒ Q 数学符号 | "循环结束了，不变量成立，断言还是推不出来" |
| "考虑执行到末尾" | "跟踪循环累积的边界关系" |
| 笼统说加前置条件 | 给出三类可加的信息：边界值、进展程度、持续成立的前置条件 |

---

## promptType=3：i 类修正（不归纳）

### 原版

```
Print loop invariants as valid C assertions that help prove the assertion.
Your previous answer '{prev}'is not inductive.
The Inductive of the loop invariant means that if the program state satisfies loop condition B, the new state obtained after the loop execution S still satisfies, i.e. {I AND B} S {I}.
The following is a counterexample given by z3: {ce}.
In order to get a correct answer, You may want to consider the special case of the program executing to the end of the loop.
Use '&&' or '||' if necessary. Don't explain. Your answer should be 'assert(...);'
```

### 优化版

```
Your invariant '{prev}' FAILED the inductiveness check:
it holds NOW, but after executing the loop body ONCE, it no longer holds.

Z3 found this concrete counterexample: {ce}
This shows two states: BEFORE the loop body (where your invariant holds)
and AFTER the loop body (where it breaks).

TO FIX: adjust the invariant so the loop body preserves it.
- Which variable changed in the loop body? Your invariant must account for its new value.
- Did the loop body create a relationship between old and new values? Capture it.
- Check: if the loop body runs {ce} → after one iteration, does the changed state still satisfy the invariant?

Output the corrected invariant as a C assertion.
Output format: assert(...);
```

### 主要改进

| 原版 | 优化版 |
|------|--------|
| {I ∧ B} S {I} 数学符号 | "现在成立，执行一轮就不成立了" |
| CE 无解释 | 解释 CE 展示了"执行前"和"执行后"两个状态 |
| "考虑执行到末尾" | "哪个变量变了？新旧值有关系吗？一轮后还满足吗？" |

---

## 总结

| 维度 | 原版 | 优化版 |
|------|------|--------|
| 语言 | 数学符号 P=>I, {I∧B}S{I} | 大白话 "循环开始前就不成立" |
| CE 位置 | 藏在段落末尾 | 放在前面，作为核心诊断 |
| 修正方向 | "考虑xxx情况"（模糊） | "放宽/加强/检查变量关系"（具体） |
| 自查问题 | 无 | 每个类型配了 2-3 个自查问题 |
| 长度 | ~80 词 | ~120 词（更多指导，不多余） |
| 变量 | cProgram + 描述 | 保留 {prev} + {ce}，同样填充 |
