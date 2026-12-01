The new results substantially strengthen the study. The local agent addressed the major methodological concerns, and the additional experiments reveal findings that the previous evaluation was hiding.

**The most important new result is the distinction between workload-scheduling quality and complete operating-decision quality.** The full 36-combination comparison is also particularly valuable because it shows how simplifications interact.

My assessment below is based on the reported reruns; I have not independently inspected the updated scripts or CSV outputs.

## **1. Assessment of the implementation changes**

| Change                                                   | Assessment                                                             |
| -------------------------------------------------------- | ---------------------------------------------------------------------- |
| Facility power constraint enforced during mode selection | Correct. Necessary even though it did not affect the reported results. |
| Evaluation without economizer re-choice                  | Important methodological improvement.                                  |
| Other/Unknown generation aggregation                     | Correct data-processing fix.                                           |
| Removal of old off-site calculation                      | Correct; avoids inconsistent accounting.                               |
| Refinery exclusion                                       | Requires stronger justification.                                       |
| Full 36-combination tables                               | Essential for the research question.                                   |

I would rerun the NYC sweep using the final code after the tolerance correction. Although a difference of \\(10^{-6}\\) kW is unlikely to affect results, the published results should correspond exactly to the final implementation.

## **2. Full decision quality: the most important new finding**

Maximum tower-only cost regret

Reference reselects cooling mode

Cooling decision retained

0%2%4%6%8%C1C2

### **C1**

This substantially changes our interpretation of C1.

Previously, C1 appeared to perform well in tower-only optimization. However, the reference controller was correcting its inability to exploit free cooling.

The increase in maximum regret from 0.45% to 7.1% reveals that:

**C1 can be sufficient for workload scheduling in this setting, but substantially less effective for combined workload scheduling and cooling control.**

### **C2**

C2 remains relatively effective under both evaluations.

| Setup      | Regret with re-choice | Regret with retained mode |
| ---------- | --------------------- | ------------------------- |
| Tower-only | 0.45%                 | 0.53%                     |
| Two-plant  | 2.05%                 | 2.08%                     |

This provides stronger evidence that C2 is a useful simplified optimization model for the tested conditions.

It does not eliminate its structural limitations, but shows that their aggregate cost consequences are relatively small in these experiments.

One remaining distinction: **requested versus realized economizer operation.** I disagree slightly with the agent's decision to record only whether the HX actually ran. Both quantities should be stored. Otherwise, we cannot identify when one model requests an operating mode that another model cannot deliver.

## **3. All 36 combinations: the most interesting new interactions**

### **Finding A — P2's feasibility problems are systematic**

Every combination involving P2 produces reference-infeasible schedules in the NYC sweep.

# **47–79%**

Reference-infeasible schedules across P2 combinations (35–59 of 75 scenarios).

0%

100%

This is stronger than the previous isolated result of 45/75.

**Insight:** P2's feasibility problems persist across different water and cooling models. They are not peculiar to its combination with W0 and C3.

### **Finding B — Simplifications can reinforce each other**

| Combination | No plan found |
| ----------- | ------------- |
| P1 with C1  | 20/75         |
| P2 with C1  | 5/75          |
| P3 with C1  | 5/75          |

P1 and C1 together miss considerably more plans than C1 combined with P3.

**Insight:** The effects of model simplification cannot necessarily be evaluated one layer at a time. Individually acceptable approximations can produce undesirable outcomes when combined.

### **Finding C — Model errors can partially compensate for each other**

| Combination | Reference-infeasible plans |
| ----------- | -------------------------- |
| P2 with C3  | 45–48/75                   |
| P2 with C1  | 35–37/75                   |

C1's more conservative cooling estimates appear to offset some of P2's underestimation of resource requirements. However, C1 also introduces missed plans.

**Insight:** Combining less accurate models can sometimes improve a particular decision metric through compensating errors, without improving the physical predictions.

I would verify this mechanism by comparing the same candidate schedules and their predicted constraint margins. The aggregate counts are consistent with the explanation but do not establish it by themselves.

### **Finding D — Water-model complexity has little influence under the current objective**

W3's maximum regret increases only from 0.05% to 0.11% when retaining cooling decisions.

The full factorial results also reportedly show little sensitivity to the water model.

**Insight:** The additional predictive detail in W3 appears to provide limited operational-cost benefits under the tested prices and constraints.

This is not evidence that water-model complexity is generally unimportant. Water accounting, water-focused objectives and water-budget constraints are different questions.

## **4. Off-site accounting changes**

| Quantity                               | Previous  | Updated   |
| -------------------------------------- | --------- | --------- |
| Off-site consumption (L/kWh IT)        | 0.26–0.28 | 0.25–0.28 |
| Including hydro evaporation            | 4.2–4.4   | 4.1–4.3   |
| Off-site withdrawal (L/kWh IT)         | 39–42     | 38–42     |
| Grid CO₂ (kg/kWh)                      | 0.219     | 0.216     |
| CO₂ per m³ of on-site water saved (kg) | 6–19      | 6–18      |

The changes are relatively small and reportedly preserve the previous conclusions.

However, I have two concerns.

**Refinery exclusion:** An unusually high water intensity alone is insufficient justification for excluding a facility. We should establish whether the reported water belongs to electricity generation, industrial processes or cogeneration, and whether the generation denominator is appropriate. Also, clarify whether 289 L/kWh refers to consumption or withdrawal before comparing it against typical once-through plants. Reporting both inclusion and exclusion scenarios is appropriate in the meantime.

**CO₂ benchmark:** The discrepancy with EIA has increased. Assigning zero emissions to unknown generation is an assumption, not a verified physical property. The updated estimate should retain this qualification.

## **5. What are our strongest conclusions now?**

| Conclusion                                                                                     | Supporting evidence                      |
| ---------------------------------------------------------------------------------------------- | ---------------------------------------- |
| Better prediction does not guarantee better feasibility.                                       | P1 versus P2                             |
| Simplifications can reinforce each other's errors.                                             | P1 combined with C1                      |
| Simplifications can compensate for each other's errors.                                        | P2 combined with C1                      |
| Reference-controller recourse can conceal control limitations.                                 | C1 regret: 0.45% → 7.1%                  |
| A simplified model can preserve low-cost decisions despite structural limitations.             | C2 regret: 0.53% in tower-only           |
| Model differences in resource predictions need not translate into equivalent cost differences. | W1–W3 comparison and C2/C3 decomposition |
| Some modeling limitations cannot be corrected by calibration alone.                            | Free-cooling reversal proposition        |

These are considerably stronger as a group than the original findings.

## **6. What should we still correct in the reporting?**

I would retain both types of regret and distinguish four feasibility outcomes.

| Metric                        | Meaning                                             |
| ----------------------------- | --------------------------------------------------- |
| False infeasibility           | No plan found despite a reference solution existing |
| False feasibility             | Returned plan violates reference constraints        |
| Common infeasibility          | Neither model finds a feasible plan                 |
| Successful plan               | Returned plan satisfies reference constraints       |
| Regret with re-choice         | Planning quality with reference cooling control     |
| Regret with retained controls | Quality of the requested operating policy           |

Additionally, reconcile the previously reported maximum tower-only regret of 0.44% with the new 0.45% figure. This is likely a reporting or rounding difference, but the summary should use consistent values.

## **7. Most important next experiments**

We have now largely addressed the original methodological concerns. I would focus the next experiments on three questions.

| Experiment                               | Research question                                                                                     |
| ---------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| **Vary objective weights**               | Does the preferred model complexity change when electricity, water or carbon dominates the objective? |
| **Vary equipment capacity and headroom** | When do prediction differences become feasibility problems?                                           |
| **Introduce explicit water budgets**     | Do simpler water models produce false feasibility, as P2 does for equipment capacity?                 |

Use the existing 36 combinations rather than introducing additional models.

## **Final assessment**

The research is moving in a productive direction. Previously, we were mainly comparing model accuracy and aggregate optimization outcomes. Now we are identifying **how model simplifications affect different decisions and interact with one another**.

The most important general insight is:

**The suitability of a physical model for optimization depends jointly on its structural assumptions, the other models it is combined with, the objective, the equipment constraints and which decisions the optimizer controls.**

The next experiments should establish the conditions under which these effects become important, rather than merely demonstrate that they exist.

----

# Response 1:

I agree with the local agent's refinements. There are two particularly important points to retain.

## **1. Compensating errors need further investigation**

Accounting for the different denominators:

| Combination | No plan found | Infeasible among returned plans |
| ----------- | ------------- | ------------------------------- |
| P2 + C1     | 5/75          | 50–52.9%                        |
| P2 + C3     | 0/75          | 60–64%                          |

The improvement remains, but it does not necessarily establish that the prediction errors compensate for each other. C1 might simply reject some problematic schedules.

We should distinguish **error cancellation in physical predictions** from **changes in the feasible decision set**. These are different mechanisms.

## **2. The CHP issue requires consistent treatment**

I agree that excluding the Delaware City refinery is justified given the mismatch between water use and the electricity denominator.

However, the same accounting principle should apply to all combined heat and power (CHP) plants. Ideally, allocate water between useful heat and electricity using a defensible method. If the necessary data are unavailable, report consistent exclusion and inclusion scenarios.

This is an accounting issue, separate from our main optimization research.

## **3. What remains before the next experiments?**

| Task                                          | Priority                                  |
| --------------------------------------------- | ----------------------------------------- |
| Rerun the sweep using the final code          | Required for reproducibility              |
| Store requested and realized economizer modes | Required for control evaluation           |
| Verify the C2/C3 decomposition independently  | Required before finalizing the summary    |
| Treat CHP plants consistently                 | Required for credible off-site accounting |
| Investigate P2/C1 compensating errors         | Useful for explaining model interactions  |

## **4. Next research experiments**

I would then proceed with the following, using the existing 36 model combinations:

| Experiment           | Research question                                                                           |
| -------------------- | ------------------------------------------------------------------------------------------- |
| Objective weights    | Does the usefulness of each model depend on what we minimize?                               |
| Equipment headroom   | When do prediction errors become consequential for feasibility?                             |
| Water budgets        | Do water-model simplifications cause false feasibility?                                     |
| Workload flexibility | Does greater scheduling flexibility amplify or reduce model-dependent decision differences? |

I would add workload flexibility to the three agreed experiments because it directly controls the opportunities available to the optimizer.

**Overall, the main methodological concerns have largely been addressed.** We should now focus less on comparing models at one operating point and more on identifying the conditions under which each level of model complexity becomes sufficient or insufficient.

That is where I see the greatest remaining research value.