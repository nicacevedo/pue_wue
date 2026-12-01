**Yes, these assumptions are plausible as starting values, but they are not equally well supported.** I found published references that can help justify or replace them.

| Parameter                | Current value      | Assessment                            | Better source                                    |
| ------------------------ | ------------------ | ------------------------------------- | ------------------------------------------------ |
| GPU-node overhead        | 1.5× GPU power     | Plausible, but hardware-dependent     | NVIDIA DGX system specifications                 |
| Network + storage        | 7% of server power | Possibly underestimated               | IEA and Berkeley Lab energy breakdowns           |
| Data-hall fan efficiency | 65%                | Reasonable engineering baseline       | DOE/PNNL and fan manufacturer data               |
| Fan pressure             | 400 Pa             | Plausible, but installation-dependent | CRAH/air-handler specifications                  |
| Air temperature rise     | 12°C               | Plausible design assumption           | ASHRAE thermal guidance and facility design data |

### **1. GPU multiplier: 1.5×**

For example, NVIDIA's [DGX H100 specifications](https://docs.nvidia.com/dgx/dgxh100-user-guide/introduction-to-dgxh100.html?utm_source=chatgpt.com) specify up to 10.2 kW for an eight-GPU system. Each H100 SXM GPU has a maximum rated power of 700 W.

That corresponds to an illustrative maximum-power ratio of:

\\[ \frac{10.2}{8\times0.7}\approx1.82 \\]

This does **not** establish a measured operational multiplier of 1.82, but demonstrates why the 1.5 assumption should not be treated as universal.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://docs.nvidia.com\&sz=32)

NVIDIA DGX H100/H200 User Guide+1



### **2. Network and storage: 7%**

The [IEA Energy and AI report](https://www.iea.org/reports/energy-and-ai/energy-demand-from-ai?utm_source=chatgpt.com) estimates that, for hyperscale data centers in 2024, servers account for approximately 76% of facility electricity, with storage and networking accounting for another 10%.

That corresponds to roughly **13% of server electricity**, compared with your 7%. It is not an exact match to your modeled facility, but suggests that 7% could be optimistic.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.iea.org\&sz=32)

IEA+1



### **3. Data-hall fans: 65%, 400 Pa and 12°C**

These values are defensible for an initial simulation.

- **65% fan efficiency:** PNNL uses this as a mechanical fan-efficiency assumption in an HVAC model. Ensure your equation also accounts for motor efficiency, unless 65% already represents total electrical efficiency.&#x20;

  [image](https://www.google.com/s2/favicons?domain=https://e3tnw.org\&sz=32)

  e3tnw\.org+1

- **400 Pa pressure:** Plausible. PNNL documents an air-handler example at 386 Pa, although it is not a data-center-specific measurement.&#x20;

  [image](https://www.google.com/s2/favicons?domain=https://e3tnw.org\&sz=32)

  e3tnw\.org

- **12°C air temperature rise:** Supported by the [Open Compute Project's colocation guidelines](https://www.opencompute.org/documents/colo-facility-guidelines-for-deployment-of-open-racks-v4-0-2-pdf?utm_source=chatgpt.com) as a common rack design value.&#x20;

  [image](https://www.google.com/s2/favicons?domain=https://www.opencompute.org\&sz=32)

  Open Compute Project



## **4. What I recommend using**

Keep your current values as baselines, but run these **illustrative sensitivity ranges**. They are test ranges, not claimed industry-wide limits.

| Parameter                  | Baseline | Suggested tests    |
| -------------------------- | -------- | ------------------ |
| GPU-node multiplier        | 1.5      | 1.3, 1.5, 1.8, 2.0 |
| Network + storage overhead | 7%       | 5%, 10%, 15%, 20%  |
| Fan efficiency             | 65%      | 50%, 65%, 75%      |
| Fan pressure               | 400 Pa   | 200, 400, 600 Pa   |
| Air temperature rise       | 12°C     | 8, 12, 15°C        |

One additional consideration: GPU-node overhead is not necessarily proportional to GPU power. Host CPUs, memory and other components consume electricity even when GPUs are idle. Eventually, an additive node-power model would be preferable to a fixed multiplier.

Also ensure the network and storage overhead excludes components already counted inside the GPU nodes.

**My conclusion:** You do not need to replace these assumptions immediately. Cite the available engineering references, clearly label the remaining values as assumed, and run sensitivity tests.

For your research, the key question is **whether these assumptions materially change the simulated electricity, water consumption, or scheduling conclusions**. If they do, those parameters deserve priority for calibration.