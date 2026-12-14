# Plain-language speaker notes for R1 (spoken script; sources last). Keys: ORIGINAL slide numbers; 'N1'..'N3' new slides.
NOTES2 = {
 1: "This is the December 10 deck with corrections from 13 December, plus three new evidence slides. "
    "When I say verified, I mean numerical checks of our code. Nothing here is a full-facility field validation yet.",
 2: "Two numbers set the scale: US data centers used 176 terawatt-hours in 2023, and India had about 1.5 gigawatts of IT capacity in mid-2025. "
    "They measure different things, so don't compare them directly. The question is how much model detail we need to make good decisions, "
    "and then how those decisions affect shared groundwater and electricity. Sources: LBNL 2024; CEEW 2026, from the December 2 deck.",
 4: "Here is the whole system on one page. The scheduler decides when work runs. IT power becomes heat. The heat leaves through a wet or a dry branch. "
    "The wet branch takes makeup water from a source, and the electricity we buy carries water used at power plants. "
    "Solid arrows are physical flows; dashed arrows are commands or attributed effects. The equipment is fixed; what we choose each hour is how to split the heat.",
 6: "P1 to P3 are curve families for server power; P4 is a candidate that also uses activity. Two different questions matter here. "
    "If we already know a server's full-load power, getting the shape right is easy: simply drawing straight lines between measured points beats our best curve. "
    "Predicting a new server is harder: about 6.5 to 9 percent error if its full-load power is known, and 40 to 60 percent if it isn't. "
    "Also, add up power at one boundary only, so host and CPU channels are not counted twice. Sources: CB01 findings F01; review recomputation.",
 7: "All heat terms refer to the same control volume. In the legacy model, all IT and conversion heat reaches the chilled-water plant. "
    "At NREL's ESIF building, about 81 percent of the loop heat goes to liquid. A full-year raw audit gives 80.9 percent, and it is still under review. "
    "That is a pathway share at one site, not a chip-capture fraction.",
 11: "C1 to C3 add physical detail, but they also change the controls: C1 has no economizer at all. "
     "One caution: we run the legacy chiller curves at 12 degrees chilled water, above the range they were fitted on. "
     "That makes the chillers look 6 to 8.5 percent more efficient for the water-cooled machine, and 2.6 to 4.5 percent for the air-cooled one. "
     "For PUE that is small, about 0.01. For whether a plan is feasible, it decides the answer. Also, C2's rated point gives 6.20, not the 6.1 we declared.",
 13: "We keep the water terms apart: evaporation, makeup, blowdown, drift and leaks. W0 is our detailed numerical reference, not a measurement. "
     "W1 to W3 are our own fits to USGS power-plant water estimates, and those estimates are themselves model output, so a good fit means we copied a model well. "
     "W4 rescales pilot-tower losses with a factor taken from W0, so it is not independent of W0. The WUE on this slide is evaporation per IT kilowatt-hour, not what operators report as withdrawal.",
 15: "Both solvers are exact on the grid of choices we give them. With a hard water cap, a shortcut that drops 'expensive' actions early can miss the best plan. "
     "So for caps we solve the full integer program or report certified bounds. In CB01, 11 of 18 capped problems are certified optimal, six have a bound, and one is proven infeasible.",
 17: "These checks show the code solves the problem we wrote down. The DP matches an exhaustive search on 1,000 cases, and stored results replay exactly. "
     "They do not show that the problem matches a real facility. That is a separate question.",
 18: "These models disagree mostly because they measure different things. WaterSplit's m1 is a makeup-type number per IT energy; applied to rejected heat it gives 7.03, "
     "which is not comparable with the others, so it is flagged. This row is not an accuracy ranking, and W0 is itself a numerical reference.",
 19: "These are our earlier runs, before the December corrections. The quadratic model P2 broke limits in 51 of 75 cases, but the cause was not its shape: "
     "on three CB01 days, once the training power endpoints match, its violations drop from 17 hours to zero. That fix is a counterfactual test, not a calibration. "
     "We also refined the decision grid from 10 to 2 percent. Water-model regrets barely move, P1 and P2 keep their order, and P2's failures rise slightly, from 51 to 55.",
 23: "Measurements point to specific fixes: flow-dependent heat transfer for dry coolers, a quadratic fan curve on the combined meter, "
     "and calibrating tower temperature and water loss together. The ESIF heat-path numbers now also have a full-year raw audit, still under review.",
 24: "Same work, fixed design in each case. Dry-only has the lowest operator cost here only because water carries a price in the objective. "
     "Without capital cost, redundancy and power-plant water, this is not a technology ranking.",
 25: "When water becomes more valuable, the plant moves heat to the dry side. That saves 45 to 61 percent of tower water, at about 59 to 76 kilowatt-hours per cubic meter saved. "
     "With New York average factors, total water consumed goes down, but water withdrawn goes up. That extra withdrawal is mostly river water that power plants return, "
     "so it is not equivalent to drinking water used on site. To compare them fairly we need stress weights and marginal, not average, grid factors.",
 26: "Here is where we stand. Verified numerically: the solvers, the certified capped solves, and clean reruns of every robustness experiment. "
     "Conditional: catalog chiller maps and pilot coolers and towers, plus the ESIF and Johra audits still under review. "
     "Open or failed: a full-facility water model, the Prineville humidification setting, groundwater identification, part-load and hydraulics, and India data.",
 27: "What comes next. First, synchronized facility data and metered pumping and recharge. Then tolerances we fix before testing. "
     "Then a corrected planning model: an exact energy balance, absolute limits on harm, and a constraint on how the aquifer responds. Network planning has not started yet.",
 28: "Three things we learned. One: P2 failed because of its endpoints and scale, not its curve shape, and C1 and C2 failed on equipment limits they leave out. "
     "Two: when we test against measurements, simple baselines often match or beat our models, so extra detail has to prove itself. "
     "Three: a facility's water-use number does not tell you its groundwater exposure. The source and the aquifer response are the open problem.",
 29: "Every result points to a commit: pue_wue b402fda, the planning repository 394880b, and the groundwater branch 77ae721. "
     "Pull requests 4 and 7 are still under review. Two caveats: the 13 December review reruns are not committed yet, "
     "and the strict replay of the empirical snapshots needs the local data archive.",
 "N1": "This slide is new. For each kind of model, we put the simplest sensible baseline next to ours, on the same test data and the same error measure. "
       "For CPU power, straight lines between measured points beat our best curve. Our water fits copy a USGS model; a simple ratio beats two of them, though W3 still wins. "
       "At ESIF, last month's HVAC power predicts the test year far better than our model, because the building changed how it ran during training. "
       "For GPUs, scaling by rated power removes most of the transfer error. For Meta, last year's water beats both of our models. "
       "This does not mean simpler is better: last year's value cannot tell you what happens if you change the controls. It means our extra detail has not yet earned its keep in most of these tests. "
       "Sources: claims C26–C29 and C16; recomputed in review on 13 December.",
 "N2": "This slide is new. It links the facility work to groundwater. Prineville's city water comes from 28 groundwater wells, according to the City's 2023 Water Master Plan. "
       "Meta's campus there withdrew 61 and consumed 38 million gallons in 2025. In Visakhapatnam, the planned Mudasarlova campus uses air-cooled chillers. "
       "Its 307 cubic meters a day, 246 fresh plus 61 recycled, cover domestic use, flushing, greenbelt and cleaning, and the named supplier does not tell us where the water finally comes from. "
       "A rough what-if: if all 246 cubic meters a day were local groundwater, the host area's extraction stage would rise 3.5 points. We don't know the real share. "
       "So a water-use number alone does not tell you the groundwater exposure. We don't assign demand to specific wells. Sources: C36, C37, C19, C40.",
 "N3": "This slide is new. With Orange County data, adding observed weather improves groundwater-level predictions a little: 3.6 percent over time and 1.1 percent across space and time. "
       "The second gain shrinks to 0.25 percent if we drop five of 149 wells, so it is fragile, and these use weather we already observed, so they are not forecasts. "
       "A follow-up reused the same test year, so we count it as development work. In a synthetic study where we know the truth, we could not identify the local response or the network. "
       "One reason is error in the pumping meters. That tells us what data we need: metered pumping and recharge with known accuracy, a fresh test period, and where each facility's water comes from. "
       "We have no dynamic India result yet. Sources: C20, C38, C39.",
}
