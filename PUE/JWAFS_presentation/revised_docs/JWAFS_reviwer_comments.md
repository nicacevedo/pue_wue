# **1. Overall assessment**

The current version is a substantial improvement over the first draft. **The scientific direction is right, but the presentation is not yet as clean or effective as it could be.** I would refine the narrative and information hierarchy rather than redesign everything visually.

I inspected both the uploaded Markdown plan and the actual 19-slide PowerPoint, including rendering the slides in LibreOffice.

| Dimension                | Assessment                           |
| ------------------------ | ------------------------------------ |
| Research alignment       | Very good                            |
| Relevance to J-WAFS      | Very good                            |
| Scientific transparency  | Good, with some corrections needed   |
| Narrative flow           | Good                                 |
| Visual simplicity        | Good                                 |
| Information density      | Still too high on slides 5–8         |
| Initial results          | Strong, but compressed               |
| Eight-minute suitability | Achievable with tighter presentation |

The principal message is correctly identified in your plan:

**The appropriate model complexity depends on the research question, the decisions being made, and the constraints imposed on the system.**

I would retain that as the central scientific contribution, while making sure the audience understands why it matters for groundwater security.

## **What is already good**

- The official project title is retained, and the current work is clearly distinguished from the eventual India application.
- The motivation uses concrete numbers rather than generic arguments about AI growth.
- The outsider research perspective is much better established.
- The distinction between prediction accuracy, feasibility and decision quality is scientifically meaningful.
- The new water-budget experiment provides a strong connection to the broader groundwater project.
- The presentation explicitly acknowledges that the reference model is simulated rather than measured.
- The dashboard is appropriately excluded from the eight-minute talk.

I would not reverse any of these decisions.

# **2. What needs improvement**

| Issue                                                               | Recommended change                                                                |
| ------------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| Slides 5–8 contain several dense tables                             | Replace most tables with short comparisons or simple diagrams                     |
| Slide 6 presents ten model labels before explaining why they matter | Emphasize the hierarchy of physical detail; retain full model names in backup     |
| Slide 7 repeats its methodology in both a diagram and a table       | Use one evaluation diagram                                                        |
| Slide 8 contains two substantial scientific findings                | Separate power-limit and water-budget results                                     |
| Slide 10 largely repeats previous takeaways                         | Combine achievements, limitations and future directions in the closing slide      |
| The India connection disappears during much of the presentation     | Introduce the link explicitly when motivating the water-budget research           |
| Limited visual evidence of the modeled physical mechanisms          | Use a simple explanatory diagram and reserve detailed physical results for backup |

The most important structural change I recommend is **splitting the current slide 8 into two slides and combining the current slides 10 and 11**. This preserves the 11-slide length while giving each major result more room.

# **3. Scientific accuracy and consistency review**

I identified several issues that should be resolved before treating the presentation as final.

| Issue                       | Assessment and correction                                                                                                                                     |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Timing**                  | The uploaded plan adds up to 7:30, not the stated 7:40.                                                                                                       |
| **Power-model failures**    | The updated heatmap supports 51/75 for P2–W0–C3. Keep the other model families fixed when making this comparison.                                             |
| **Water-budget failures**   | The reported percentages use 36–37 returned plans per model, not all 40 attempted scenarios. The missing cases and precise denominators need confirmation.    |
| **Water-budget definition** | Explicitly distinguish whether the constraint applies to consumption, withdrawal or externally supplied water.                                                |
| **Regret**                  | The earlier Summary gives 0.44% re-pick regret and 0.53% kept regret for C2 in the tower-only experiment. The updated backup slide appears to conflate these. |
| **Energy–water trade-off**  | The updated numerical ranges need confirmation against the latest CSV. The figure still contains the older 60 and 85 kWh/m³ guide lines.                      |
| **Dry cooling**             | Can require additional electricity, rather than necessarily requiring more electricity under all conditions.                                                  |
| **Groundwater constraints** | A daily facility water budget is a useful abstraction, but not equivalent to a sustainable aquifer extraction constraint.                                     |
| **Literature positioning**  | Existing researchers already model and optimize data center operations. Our emphasis is evaluating the consequences of alternative model structures.          |
| **Validation**              | Agreement with the detailed reference establishes model consistency, not real-world operational accuracy.                                                     |

The supplied plan and deck establish the updated experimental claims, but the raw CSV files and newer Robustness report were not supplied. I would therefore treat those results as **reported preliminary findings pending numerical verification**, rather than independently reproduced results.&#x20;

plan_revised.md



The principal external motivation statistics are supported by LBNL, CEEW, Google, EIA and Virginia JLARC.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://escholarship.org\&sz=32)

eScholarship+4



# **4. Revised presentation design**

I have implemented a revised version, preserving the plain academic style and keeping the original files untouched.

**Revised PowerPoint**

11 main slides · 9 backup slides · Timed speaker script

Download PowerPoint

**PDF preview**

Download PDF

**Revised Markdown plan**

Slide-by-slide content, timing, speaking script and verification checklist

Download Markdown

## **Proposed final structure**

| #  | Slide title                                        | Time     |
| -- | -------------------------------------------------- | -------- |
| 1  | Protecting community groundwater security          | 0:10     |
| 2  | Data center infrastructure is expanding rapidly    | 0:40     |
| 3  | Water demand is both on-site and upstream          | 0:45     |
| 4  | Computation couples electricity, heat and water    | 0:35     |
| 5  | Outside researchers see only parts of the system   | 0:40     |
| 6  | Sufficient model detail depends on the question    | 0:45     |
| 7  | We test models through the plans they produce      | 0:40     |
| 8  | Small power errors can break capacity limits       | 0:45     |
| 9  | Water-model detail matters when water is capped    | 0:50     |
| 10 | Saving on-site water can require more electricity  | 0:45     |
| 11 | From facility models to groundwater-aware planning | 0:45     |
|    | **Total**                                          | **7:20** |

### **Presentation time allocation**

Motivation and physical context

**2:10**

Research challenge and methodology

**2:05**

Three research findings

**2:20**

Future directions

**0:45**

Remaining buffer

**40 seconds**

The speaker script contains approximately 780 words, leaving room for pauses, transitions and explaining the visuals.

# **5. The three most important results**

The presentation should communicate three complementary findings, rather than a collection of simulation statistics.

Slide 8 — Power models

**Better predictions do not guarantee feasibility**

| Model | CPU error | Reference violations |
| ----- | --------- | -------------------- |
| P1    | 4.2%      | 0/75                 |
| P2    | 3.0%      | 51/75                |
| P3    | 1.6%      | 0/75                 |

Reported results with W0 and C3 fixed.

Slide 9 — Water models

**Model fidelity becomes important under hard water limits**

W1

**56%**

W2

**70%**

W3

**51%**

Reported proportion of returned plans exceeding the reference water budget.

Slide 10 — Cooling decisions

**Saving water can increase electricity requirements**

# **45–61%**

Less tower water

# **59–76 kWh/m³**

Additional electricity per unit of water saved

Reported updated simulation ranges; responding operating scenarios.

Together, these answer three questions:

- Why does model accuracy matter?
- When does model complexity become necessary?
- Why must electricity and water be considered jointly?

This is a much stronger scientific narrative than presenting the individual P, W and C model families as separate research achievements.

# **6. What should remain outside the main presentation?**

The following material is valuable, but should be reserved for the backup slides or future research discussions.

| Material                                                | Placement              |
| ------------------------------------------------------- | ---------------------- |
| Complete model equations                                | Backup                 |
| Benchmark prediction results                            | Backup                 |
| All 36 model combinations                               | Backup                 |
| Weather sensitivity and hourly time series              | Backup                 |
| Water-price response curves                             | Backup                 |
| Safety margins and robustness details                   | Backup, once verified  |
| Reproducing research questions from previous literature | Future experiments     |
| Interactive calculator                                  | Internal research tool |
| India-specific simulations                              | Future research        |

I would particularly retain the proposed literature-comparison experiments as a research direction. Testing whether different model complexities reproduce conclusions from previous studies could become a meaningful extension of your work.

# **7. Final recommendation**

I would use the revised deck as the working version for discussion with your advisors.

The presentation is now organized around a clear progression:

**Societal relevance → Physical system → Research challenge → Model fidelity → Operational findings → Groundwater security.**

I would avoid adding more main slides, equations or experimental results at this stage. The remaining improvements should focus on verifying numerical results, refining the spoken narrative and ensuring that the connection to the original groundwater project is understood.

**Outstanding checks:** the latest Robustness results, raw simulation CSVs, exact dataset identifiers and author/presenter arrangement. The revised deck explicitly preserves these limitations. I rendered and visually inspected the presentation, but the underlying simulations have not been independently rerun.

The goal is not to show everything you have done. It is to make the audience understand **why what you have done matters, what you have learned, and what it enables next.**