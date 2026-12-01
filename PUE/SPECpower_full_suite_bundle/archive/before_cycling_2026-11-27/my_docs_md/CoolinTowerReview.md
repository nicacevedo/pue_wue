A cooling tower is essentially the **final point at which heat leaves the water loop and is released into the outdoor atmosphere.**

And your intuition is very close: we do convert some of the water into water vapor, and we do use fans to carry it away. However, we don't boil the water, and we only evaporate a very small fraction of it. That small fraction is enough to cool the remaining water significantly.

I'll focus on a conventional open-circuit, mechanical-draft evaporative cooling tower, commonly used in data centers, industrial facilities and power plants.

# **1. Where the cooling tower sits in the system**

Imagine the following simplified condenser water loop.
![585](data:image/svg+xml;charset=utf-8,%3Csvg%20font-family%3D%22-apple-system-body%2C%20ui-sans-serif%2C%20-apple-system%2C%20system-ui%2C%20%26quot%3BSegoe%20UI%26quot%3B%2C%20Helvetica%2C%20%26quot%3BApple%20Color%20Emoji%26quot%3B%2C%20Arial%2C%20sans-serif%2C%20%26quot%3BSegoe%20UI%20Emoji%26quot%3B%2C%20%26quot%3BSegoe%20UI%20Symbol%26quot%3B%22%20font-weight%3D%22400%22%20data-d-component%3D%22svg%22%20fill%3D%22currentColor%22%20style%3D%22color%3Argb\(13%2C%2013%2C%2013\)%22%20viewBox%3D%220%200%20340%20220%22%20width%3D%22100%25%22%20xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%3E%3Cdefs%3E%3Cmarker%20id%3D%22redarr%22%20markerWidth%3D%227%22%20markerHeight%3D%227%22%20refX%3D%225%22%20refY%3D%223%22%20orient%3D%22auto%22%3E%3Cpath%20d%3D%22M0%200%20L6%203%20L0%206%20Z%22%20fill%3D%22%23DC6046%22%2F%3E%3C%2Fmarker%3E%3Cmarker%20id%3D%22bluearr%22%20markerWidth%3D%227%22%20markerHeight%3D%227%22%20refX%3D%225%22%20refY%3D%223%22%20orient%3D%22auto%22%3E%3Cpath%20d%3D%22M0%200%20L6%203%20L0%206%20Z%22%20fill%3D%22%233284CE%22%2F%3E%3C%2Fmarker%3E%3C%2Fdefs%3E%3Crect%20x%3D%228%22%20y%3D%2270%22%20width%3D%22114%22%20height%3D%2294%22%20rx%3D%229%22%20fill%3D%22%238b9199%22%20fill-opacity%3D%22.12%22%20stroke%3D%22%238b9199%22%2F%3E%3Ctext%20x%3D%2265%22%20y%3D%2295%22%20font-size%3D%2212%22%20fill%3D%22currentColor%22%20text-anchor%3D%22middle%22%20font-weight%3D%22600%22%3EHeat%20source%3C%2Ftext%3E%3Ctext%20x%3D%2265%22%20y%3D%22115%22%20font-size%3D%2210%22%20fill%3D%22currentColor%22%20text-anchor%3D%22middle%22%3EChiller%20condenser%3C%2Ftext%3E%3Ctext%20x%3D%2265%22%20y%3D%22129%22%20font-size%3D%2210%22%20fill%3D%22currentColor%22%20text-anchor%3D%22middle%22%3Eor%20heat%20exchanger%3C%2Ftext%3E%3Cpath%20d%3D%22M122%2082%20H276%20V96%22%20fill%3D%22none%22%20stroke%3D%22%23DC6046%22%20stroke-width%3D%225%22%20marker-end%3D%22url\(%23redarr\)%22%2F%3E%3Ctext%20x%3D%22190%22%20y%3D%2259%22%20font-size%3D%2212%22%20fill%3D%22%23DC6046%22%20text-anchor%3D%22middle%22%20font-weight%3D%22600%22%3EHot%20water%3C%2Ftext%3E%3Ctext%20x%3D%22190%22%20y%3D%2273%22%20font-size%3D%2211%22%20fill%3D%22%23DC6046%22%20text-anchor%3D%22middle%22%3E35%C2%B0C%20%2F%2095%C2%B0F%3C%2Ftext%3E%3Cpath%20d%3D%22M239%2093%20L247%20122%20L232%20172%20H322%20L307%20122%20L315%2093%20Z%22%20fill%3D%22%2389939e%22%20fill-opacity%3D%22.12%22%20stroke%3D%22%2389939e%22%20stroke-width%3D%221.5%22%2F%3E%3Crect%20x%3D%22244%22%20y%3D%22155%22%20width%3D%2266%22%20height%3D%2211%22%20rx%3D%222%22%20fill%3D%22%233284CE%22%20fill-opacity%3D%22.55%22%2F%3E%3Cpath%20d%3D%22M252%20114%20V148%22%20stroke%3D%22%233284CE%22%20stroke-width%3D%222%22%20stroke-dasharray%3D%224%204%22%2F%3E%3Cpath%20d%3D%22M265%20114%20V148%22%20stroke%3D%22%233284CE%22%20stroke-width%3D%222%22%20stroke-dasharray%3D%224%204%22%2F%3E%3Cpath%20d%3D%22M278%20114%20V148%22%20stroke%3D%22%233284CE%22%20stroke-width%3D%222%22%20stroke-dasharray%3D%224%204%22%2F%3E%3Cpath%20d%3D%22M291%20114%20V148%22%20stroke%3D%22%233284CE%22%20stroke-width%3D%222%22%20stroke-dasharray%3D%224%204%22%2F%3E%3Cpath%20d%3D%22M304%20114%20V148%22%20stroke%3D%22%233284CE%22%20stroke-width%3D%222%22%20stroke-dasharray%3D%224%204%22%2F%3E%3Cpath%20d%3D%22M277%20173%20V194%20H65%20V165%22%20fill%3D%22none%22%20stroke%3D%22%233284CE%22%20stroke-width%3D%225%22%20marker-end%3D%22url\(%23bluearr\)%22%2F%3E%3Ccircle%20cx%3D%22169%22%20cy%3D%22194%22%20r%3D%2212%22%20stroke%3D%22%233284CE%22%20stroke-width%3D%222%22%20fill%3D%22%23daeafa%22%2F%3E%3Cpath%20d%3D%22M176%20194%20L163%20187%20V201%20Z%22%20fill%3D%22%233284CE%22%2F%3E%3Ctext%20x%3D%22169%22%20y%3D%22215%22%20font-size%3D%2210%22%20fill%3D%22currentColor%22%20text-anchor%3D%22middle%22%3EPump%3C%2Ftext%3E%3Ctext%20x%3D%22169%22%20y%3D%22150%22%20font-size%3D%2212%22%20fill%3D%22%233284CE%22%20font-weight%3D%22600%22%20text-anchor%3D%22middle%22%3ECold%20water%3C%2Ftext%3E%3Ctext%20x%3D%22169%22%20y%3D%22165%22%20font-size%3D%2211%22%20fill%3D%22%233284CE%22%20text-anchor%3D%22middle%22%3E30%C2%B0C%20%2F%2086%C2%B0F%3C%2Ftext%3E%3Cpath%20d%3D%22M255%2086%20V34%22%20stroke%3D%22%23DC6046%22%20stroke-width%3D%222.5%22%20stroke-dasharray%3D%225%203%22%20marker-end%3D%22url\(%23redarr\)%22%2F%3E%3Cpath%20d%3D%22M278%2086%20V34%22%20stroke%3D%22%23DC6046%22%20stroke-width%3D%222.5%22%20stroke-dasharray%3D%225%203%22%20marker-end%3D%22url\(%23redarr\)%22%2F%3E%3Cpath%20d%3D%22M301%2086%20V34%22%20stroke%3D%22%23DC6046%22%20stroke-width%3D%222.5%22%20stroke-dasharray%3D%225%203%22%20marker-end%3D%22url\(%23redarr\)%22%2F%3E%3Ctext%20x%3D%22277%22%20y%3D%2213%22%20font-size%3D%2211%22%20font-weight%3D%22600%22%20fill%3D%22%23DC6046%22%20text-anchor%3D%22middle%22%3EHeat%20to%20atmosphere%3C%2Ftext%3E%3Ctext%20x%3D%22277%22%20y%3D%22108%22%20font-size%3D%2210%22%20fill%3D%22currentColor%22%20font-weight%3D%22600%22%20text-anchor%3D%22middle%22%3ETower%3C%2Ftext%3E%3C%2Fsvg%3E)

The water absorbs heat from the condenser or heat exchanger, increases in temperature, travels to the cooling tower, releases that heat and returns at a lower temperature.

The same water is continuously recirculated, except for relatively small water losses.

# **2. What exactly happens inside the cooling tower?**

![[Pasted image 20261126190322.png]]

[Counter flow induced draft principe cooling tower type outline diagram](https://images.openai.com/static-rsc-4/TWdTaU5TXLcB7sB7vlCUBXOS0lyNG74wUN_t3Rhjco2RCQlsU0EX34Dw3YKzrX8988cPBzJj4Ve60nklHisEspR7XWKUkUR3qnIwqR_Uvl18fxmFo2y2JLdRb8cf71HqWCtiy2Cgt_QpWz6neyj6HAdAdTRoUW5wJ8llO9jmhWpeXLgpWpenYLUhnoYFFi_q?purpose=inline)

[gettyimages.com](https://www.gettyimages.com/?utm_source=chatgpt.com)

This is a counterflow induced-draft cooling tower. Let's break it into six very simple steps.

[HVAC Cooling Tower Spray Nozzle Service Cooling Tower Cooling Tower Spray Nozzle Cleaning Malaysia, KL, Selangor Services, Provider, Training, Exporter | EKG M & E SDN. BHD.](https://images.openai.com/static-rsc-4/IlrR2H1Z8ykrTnSmxQ-AjK7IRfRlCNmdRSpafscegdyUmWMXrw4o9PD1hb8qg-V3r8oUTzVYmFr7_rhlyXw3i1jvUdwyN6FZOodGDGuAf01IsbwczWX7FRJd5sInNV5PbuF4o9fKtCU03vt7F8XOok5P348cRItsLe1GR_Qtpos?purpose=inline)

**Step 1 — Hot water enters at the top**

The pump delivers the heated water through a pipe into a distribution system near the top of the tower. Spray nozzles distribute the water evenly downward.

[Film Fill vs Splash Fill in Industrial Cooling Towers-cooling tower fill factory](https://images.openai.com/static-rsc-4/B6U9L11mImTz3Zd5kVzeYbzHtJluiYLDJuokc2NWTSwlAhGcnmTkjAzQGaw2GzIuNE9BiiGNHm_4FLS1Kj8Uzx4zlp0Zhtj3h777zbWFrLzN4OgJZVbsq9JLHYkb2MzZvhhF08kd9_c8Di9UdySud37GM07eZqiWZlzErDr39hA?purpose=inline)

**Step 2 — Water passes through the fill**

The fill consists of specially shaped sheets or structures, usually plastic, that spread the water into thin films or small droplets. This dramatically increases the surface area exposed to air.

[TANDEM® fan Series - Cofimco](https://images.openai.com/static-rsc-4/uWKkO8q_OopI_2Sfs_80_GoDFdhHWNlWIdYHua0nN6RVT22AjHkG494nPUHX-fQ-h1UQ9zAVm976WT_KjLUlV4YvrsDyjOJDXQzz1o98-v2iFrV6yLgjU0Yz7GprULNj9NVrGWJ65xnUtUxhlqSRzZcaMHkAmfXoJI7bSy5hwJA?purpose=inline)

**Step 3 — Fans pull outdoor air through the tower**

Outdoor air enters near the bottom and travels upward, in the opposite direction to the falling water. This creates continuous contact between air and water.

[Vantaggi delle torri di raffreddamento nella produzione industriale - frimec.eu](https://images.openai.com/static-rsc-4/dURZyGDjw1qC_lEJ5NLNu_QjH2xHI9m8vWf1bBmEoZv4DEjyIEJRwwt_Uwic4qHfXZq3YW7nxbqE92KUDnGfRxIC9TjWVOgBj6R4FZ_mRPwEnVTuB9R9mJvoKQoRgG_EI-RrLfz6IJGwajgBlJkGg-yE6krLhUeH5aX5E648qDU?purpose=inline)

**Step 4 — A small portion of the water evaporates**

Some liquid water becomes water vapor, absorbing thermal energy in the process. The remaining liquid water becomes colder. Direct heat transfer between the water and air also takes place.

[From Idle to Ideal: How to Safely Start Your Cooling Tower](https://images.openai.com/static-rsc-4/n2Dwpz2NDYMrVJTQrXZqwE7mIrMUMIlmmSM04nAWmF3lcamx-XYBCbvp1Ti5QRWh2bDC1RRJJeWcBBN-5p3LHbVGdN2v77qtC4w-UD1tZxVSsAW4HQP1IO8Zo1iNIH_GgNuYKtHdT-ac2XGsieclf3mxvksE-7InLdHzH3VM46Y?purpose=inline)

**Step 5 — Moist air exits the tower**

The fan exhausts the humid air into the atmosphere. Drift eliminators capture entrained liquid water droplets while allowing air and water vapor to escape.

[冷却塔レジオネラ対策　薬品洗浄](https://images.openai.com/static-rsc-4/3UMXFZ7qfgMwMV1HPFumugMHASjGdKznqjHjBJ64yxo6mhIH6AOZXC3Qcqj2KtSyM0m6NIHO1CSfApwwNGvYtgsT6tWcauLwALQoFZXxiFccy2XAEh1g_i8RaBWxqzbDdp1782OxcVOBbKcyA5PYsoZqaXgoLdlrEXj48VGvwdw?purpose=inline)

**Step 6 — Cold water collects at the bottom**

The remaining water falls into a collection basin and is pumped back to the chiller or heat exchanger to absorb heat again.

That's essentially the entire mechanical process.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://handbook.ashrae.org\&sz=32)

ASHRAE Handbook Online+1



# **3. Why does evaporation actually cool the water?**

This is the most important physical concept behind a cooling tower.

Imagine getting out of a swimming pool on a windy day. Even if the outdoor air is relatively warm, you feel cold.

Why? Because the water on your skin evaporates, taking thermal energy away from your body.

A cooling tower deliberately recreates this phenomenon on an industrial scale.

![546](data:image/svg+xml;charset=utf-8,%3Csvg%20font-family%3D%22-apple-system-body%2C%20ui-sans-serif%2C%20-apple-system%2C%20system-ui%2C%20%26quot%3BSegoe%20UI%26quot%3B%2C%20Helvetica%2C%20%26quot%3BApple%20Color%20Emoji%26quot%3B%2C%20Arial%2C%20sans-serif%2C%20%26quot%3BSegoe%20UI%20Emoji%26quot%3B%2C%20%26quot%3BSegoe%20UI%20Symbol%26quot%3B%22%20font-weight%3D%22400%22%20data-d-component%3D%22svg%22%20fill%3D%22currentColor%22%20style%3D%22color%3Argb\(13%2C%2013%2C%2013\)%22%20viewBox%3D%220%200%20340%20210%22%20width%3D%22100%25%22%20xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%3E%3Cdefs%3E%3Cmarker%20id%3D%22evaparr%22%20markerWidth%3D%226%22%20markerHeight%3D%226%22%20refX%3D%225%22%20refY%3D%223%22%20orient%3D%22auto%22%3E%3Cpath%20d%3D%22M0%200%20L6%203%20L0%206%20Z%22%20fill%3D%22%23DC6046%22%2F%3E%3C%2Fmarker%3E%3C%2Fdefs%3E%3Crect%20x%3D%2212%22%20y%3D%22105%22%20width%3D%22145%22%20height%3D%2280%22%20rx%3D%225%22%20fill%3D%22%23DC6046%22%20fill-opacity%3D%22.12%22%2F%3E%3Crect%20x%3D%22183%22%20y%3D%22105%22%20width%3D%22145%22%20height%3D%2280%22%20rx%3D%225%22%20fill%3D%22%233284CE%22%20fill-opacity%3D%22.15%22%2F%3E%3Ccircle%20cx%3D%2225%22%20cy%3D%22116%22%20r%3D%224.5%22%20fill%3D%22%23DC6046%22%2F%3E%3Cpath%20d%3D%22M18%20121%20l4%20-3%20M30%20112%20l4%20-3%22%20stroke%3D%22%23DC6046%22%20stroke-width%3D%221.2%22%2F%3E%3Ccircle%20cx%3D%2244%22%20cy%3D%22116%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%2263%22%20cy%3D%22116%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%2282%22%20cy%3D%22116%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Cpath%20d%3D%22M75%20121%20l4%20-3%20M87%20112%20l4%20-3%22%20stroke%3D%22%23DC6046%22%20stroke-width%3D%221.2%22%2F%3E%3Ccircle%20cx%3D%22101%22%20cy%3D%22116%22%20r%3D%224.5%22%20fill%3D%22%23DC6046%22%2F%3E%3Ccircle%20cx%3D%22120%22%20cy%3D%22116%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22139%22%20cy%3D%22116%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Cpath%20d%3D%22M132%20121%20l4%20-3%20M144%20112%20l4%20-3%22%20stroke%3D%22%23DC6046%22%20stroke-width%3D%221.2%22%2F%3E%3Ccircle%20cx%3D%2225%22%20cy%3D%22134%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%2244%22%20cy%3D%22134%22%20r%3D%224.5%22%20fill%3D%22%23DC6046%22%2F%3E%3Ccircle%20cx%3D%2263%22%20cy%3D%22134%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Cpath%20d%3D%22M56%20139%20l4%20-3%20M68%20130%20l4%20-3%22%20stroke%3D%22%23DC6046%22%20stroke-width%3D%221.2%22%2F%3E%3Ccircle%20cx%3D%2282%22%20cy%3D%22134%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22101%22%20cy%3D%22134%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22120%22%20cy%3D%22134%22%20r%3D%224.5%22%20fill%3D%22%23DC6046%22%2F%3E%3Cpath%20d%3D%22M113%20139%20l4%20-3%20M125%20130%20l4%20-3%22%20stroke%3D%22%23DC6046%22%20stroke-width%3D%221.2%22%2F%3E%3Ccircle%20cx%3D%22139%22%20cy%3D%22134%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%2225%22%20cy%3D%22152%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%2244%22%20cy%3D%22152%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Cpath%20d%3D%22M37%20157%20l4%20-3%20M49%20148%20l4%20-3%22%20stroke%3D%22%23DC6046%22%20stroke-width%3D%221.2%22%2F%3E%3Ccircle%20cx%3D%2263%22%20cy%3D%22152%22%20r%3D%224.5%22%20fill%3D%22%23DC6046%22%2F%3E%3Ccircle%20cx%3D%2282%22%20cy%3D%22152%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22101%22%20cy%3D%22152%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Cpath%20d%3D%22M94%20157%20l4%20-3%20M106%20148%20l4%20-3%22%20stroke%3D%22%23DC6046%22%20stroke-width%3D%221.2%22%2F%3E%3Ccircle%20cx%3D%22120%22%20cy%3D%22152%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22139%22%20cy%3D%22152%22%20r%3D%224.5%22%20fill%3D%22%23DC6046%22%2F%3E%3Ccircle%20cx%3D%2225%22%20cy%3D%22170%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Cpath%20d%3D%22M18%20175%20l4%20-3%20M30%20166%20l4%20-3%22%20stroke%3D%22%23DC6046%22%20stroke-width%3D%221.2%22%2F%3E%3Ccircle%20cx%3D%2244%22%20cy%3D%22170%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%2263%22%20cy%3D%22170%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%2282%22%20cy%3D%22170%22%20r%3D%224.5%22%20fill%3D%22%23DC6046%22%2F%3E%3Cpath%20d%3D%22M75%20175%20l4%20-3%20M87%20166%20l4%20-3%22%20stroke%3D%22%23DC6046%22%20stroke-width%3D%221.2%22%2F%3E%3Ccircle%20cx%3D%22101%22%20cy%3D%22170%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22120%22%20cy%3D%22170%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22139%22%20cy%3D%22170%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Cpath%20d%3D%22M132%20175%20l4%20-3%20M144%20166%20l4%20-3%22%20stroke%3D%22%23DC6046%22%20stroke-width%3D%221.2%22%2F%3E%3Ccircle%20cx%3D%22196%22%20cy%3D%22116%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22215%22%20cy%3D%22116%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22234%22%20cy%3D%22116%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22253%22%20cy%3D%22116%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22272%22%20cy%3D%22116%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22291%22%20cy%3D%22116%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22310%22%20cy%3D%22116%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22196%22%20cy%3D%22134%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22215%22%20cy%3D%22134%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22234%22%20cy%3D%22134%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22253%22%20cy%3D%22134%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22272%22%20cy%3D%22134%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22291%22%20cy%3D%22134%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22310%22%20cy%3D%22134%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22196%22%20cy%3D%22152%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22215%22%20cy%3D%22152%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22234%22%20cy%3D%22152%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22253%22%20cy%3D%22152%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22272%22%20cy%3D%22152%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22291%22%20cy%3D%22152%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22310%22%20cy%3D%22152%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22196%22%20cy%3D%22170%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22215%22%20cy%3D%22170%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22234%22%20cy%3D%22170%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22253%22%20cy%3D%22170%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Ccircle%20cx%3D%22272%22%20cy%3D%22170%22%20r%3D%224.5%22%20fill%3D%22%23559bd2%22%2F%3E%3Cpath%20d%3D%22M12%20105%20H157%20M183%20105%20H328%22%20stroke%3D%22%233284CE%22%20stroke-width%3D%222%22%2F%3E%3Cpath%20d%3D%22M208%20100%20Q200%2077%20208%2057%22%20fill%3D%22none%22%20stroke%3D%22%23DC6046%22%20stroke-dasharray%3D%224%203%22%20stroke-width%3D%221.7%22%20marker-end%3D%22url\(%23evaparr\)%22%2F%3E%3Ccircle%20cx%3D%22208%22%20cy%3D%2244%22%20r%3D%224.5%22%20fill%3D%22%23DC6046%22%2F%3E%3Cpath%20d%3D%22M253%20100%20Q245%2077%20253%2057%22%20fill%3D%22none%22%20stroke%3D%22%23DC6046%22%20stroke-dasharray%3D%224%203%22%20stroke-width%3D%221.7%22%20marker-end%3D%22url\(%23evaparr\)%22%2F%3E%3Ccircle%20cx%3D%22253%22%20cy%3D%2244%22%20r%3D%224.5%22%20fill%3D%22%23DC6046%22%2F%3E%3Cpath%20d%3D%22M298%20100%20Q290%2077%20298%2057%22%20fill%3D%22none%22%20stroke%3D%22%23DC6046%22%20stroke-dasharray%3D%224%203%22%20stroke-width%3D%221.7%22%20marker-end%3D%22url\(%23evaparr\)%22%2F%3E%3Ccircle%20cx%3D%22298%22%20cy%3D%2244%22%20r%3D%224.5%22%20fill%3D%22%23DC6046%22%2F%3E%3Ctext%20x%3D%22255%22%20y%3D%2217%22%20text-anchor%3D%22middle%22%20font-size%3D%2211%22%20font-weight%3D%22600%22%20fill%3D%22%23DC6046%22%3EEscaping%20molecules%3C%2Ftext%3E%3Ctext%20x%3D%22255%22%20y%3D%2230%22%20text-anchor%3D%22middle%22%20font-size%3D%2210%22%20fill%3D%22currentColor%22%3ECarry%20energy%20away%3C%2Ftext%3E%3Cpath%20d%3D%22M162%20145%20H178%22%20stroke%3D%22currentColor%22%20stroke-width%3D%221.5%22%2F%3E%3Cpath%20d%3D%22M173%20141%20L178%20145%20L173%20149%22%20fill%3D%22none%22%20stroke%3D%22currentColor%22%20stroke-width%3D%221.5%22%2F%3E%3Ctext%20x%3D%2284%22%20y%3D%2293%22%20font-size%3D%2212%22%20fill%3D%22%23DC6046%22%20text-anchor%3D%22middle%22%20font-weight%3D%22600%22%3EWarmer%20water%3C%2Ftext%3E%3Ctext%20x%3D%22255%22%20y%3D%2293%22%20font-size%3D%2212%22%20fill%3D%22%233284CE%22%20text-anchor%3D%22middle%22%20font-weight%3D%22600%22%3ECooler%20water%3C%2Ftext%3E%3Ctext%20x%3D%2284%22%20y%3D%22201%22%20font-size%3D%2210%22%20fill%3D%22currentColor%22%20text-anchor%3D%22middle%22%3EHigher%20average%20energy%3C%2Ftext%3E%3Ctext%20x%3D%22255%22%20y%3D%22201%22%20font-size%3D%2210%22%20fill%3D%22currentColor%22%20text-anchor%3D%22middle%22%3ELower%20average%20energy%3C%2Ftext%3E%3C%2Fsvg%3E)

Conceptual molecular representation of evaporative cooling.

Water molecules are constantly moving. Some have more energy than others. Molecules with sufficient energy can escape from the liquid surface and become water vapor.

As this happens, energy is removed from the liquid.

Lower average molecular kinetic energy means a lower water temperature.

**Water does not need to reach 100°C to evaporate.** Evaporation and boiling are different processes.

## **The math behind it**

There are two fundamental thermal properties you need to understand.

Specific heat capacity of water

# **4.18**

**kJ/kg·°C**

Energy needed to heat 1 kg of water by 1°C.

Latent heat of vaporization

# **\~2,430**

**kJ/kg**

Energy needed to evaporate 1 kg of water near 30°C.

Notice the enormous difference between these numbers.

If you evaporate just 1 kg of water, you absorb approximately 2,430 kJ of energy.

That is approximately enough energy to cool 116 kg of liquid water by 5°C.

$$\frac{2,430}{4.18\times5}\approx116\text{ kg}$$

That's why evaporative cooling is so effective. You sacrifice a tiny amount of water to cool a much larger amount of water.

# **4. The two mechanisms of heat rejection**

There are actually two mechanisms working simultaneously inside the tower.
![](data:image/svg+xml;charset=utf-8,%3Csvg%20font-family%3D%22-apple-system-body%2C%20ui-sans-serif%2C%20-apple-system%2C%20system-ui%2C%20%26quot%3BSegoe%20UI%26quot%3B%2C%20Helvetica%2C%20%26quot%3BApple%20Color%20Emoji%26quot%3B%2C%20Arial%2C%20sans-serif%2C%20%26quot%3BSegoe%20UI%20Emoji%26quot%3B%2C%20%26quot%3BSegoe%20UI%20Symbol%26quot%3B%22%20font-weight%3D%22400%22%20data-d-component%3D%22svg%22%20fill%3D%22currentColor%22%20style%3D%22color%3Argb\(13%2C%2013%2C%2013\)%22%20viewBox%3D%220%200%20160%20120%22%20width%3D%22100%25%22%20xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%3E%3Crect%20x%3D%225%22%20y%3D%2280%22%20width%3D%22150%22%20height%3D%2235%22%20rx%3D%225%22%20fill%3D%22%233284CE%22%20fill-opacity%3D%22.22%22%2F%3E%3Cpath%20d%3D%22M5%2080%20H155%22%20stroke%3D%22%233284CE%22%20stroke-width%3D%222%22%2F%3E%3Cpath%20d%3D%22M30%2072%20Q18%2050%2030%2027%22%20stroke%3D%22%23DC6046%22%20stroke-width%3D%222%22%20stroke-dasharray%3D%224%203%22%20fill%3D%22none%22%2F%3E%3Cpath%20d%3D%22M26%2034%20L30%2026%20L34%2034%22%20stroke%3D%22%23DC6046%22%20fill%3D%22none%22%20stroke-width%3D%222%22%2F%3E%3Ccircle%20cx%3D%2230%22%20cy%3D%2216%22%20r%3D%224%22%20fill%3D%22%23DC6046%22%2F%3E%3Cpath%20d%3D%22M80%2072%20Q68%2050%2080%2027%22%20stroke%3D%22%23DC6046%22%20stroke-width%3D%222%22%20stroke-dasharray%3D%224%203%22%20fill%3D%22none%22%2F%3E%3Cpath%20d%3D%22M76%2034%20L80%2026%20L84%2034%22%20stroke%3D%22%23DC6046%22%20fill%3D%22none%22%20stroke-width%3D%222%22%2F%3E%3Ccircle%20cx%3D%2280%22%20cy%3D%2216%22%20r%3D%224%22%20fill%3D%22%23DC6046%22%2F%3E%3Cpath%20d%3D%22M130%2072%20Q118%2050%20130%2027%22%20stroke%3D%22%23DC6046%22%20stroke-width%3D%222%22%20stroke-dasharray%3D%224%203%22%20fill%3D%22none%22%2F%3E%3Cpath%20d%3D%22M126%2034%20L130%2026%20L134%2034%22%20stroke%3D%22%23DC6046%22%20fill%3D%22none%22%20stroke-width%3D%222%22%2F%3E%3Ccircle%20cx%3D%22130%22%20cy%3D%2216%22%20r%3D%224%22%20fill%3D%22%23DC6046%22%2F%3E%3Ctext%20x%3D%2280%22%20y%3D%22102%22%20text-anchor%3D%22middle%22%20font-size%3D%2211%22%20fill%3D%22currentColor%22%3ELiquid%20water%3C%2Ftext%3E%3C%2Fsvg%3E)![](data:image/svg+xml;charset=utf-8,%3Csvg%20font-family%3D%22-apple-system-body%2C%20ui-sans-serif%2C%20-apple-system%2C%20system-ui%2C%20%26quot%3BSegoe%20UI%26quot%3B%2C%20Helvetica%2C%20%26quot%3BApple%20Color%20Emoji%26quot%3B%2C%20Arial%2C%20sans-serif%2C%20%26quot%3BSegoe%20UI%20Emoji%26quot%3B%2C%20%26quot%3BSegoe%20UI%20Symbol%26quot%3B%22%20font-weight%3D%22400%22%20data-d-component%3D%22svg%22%20fill%3D%22currentColor%22%20style%3D%22color%3Argb\(13%2C%2013%2C%2013\)%22%20viewBox%3D%220%200%20160%20120%22%20width%3D%22100%25%22%20xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%3E%3Crect%20x%3D%225%22%20y%3D%2280%22%20width%3D%22150%22%20height%3D%2235%22%20rx%3D%225%22%20fill%3D%22%23DC6046%22%20fill-opacity%3D%22.2%22%2F%3E%3Cpath%20d%3D%22M5%2080%20H155%22%20stroke%3D%22%23DC6046%22%20stroke-width%3D%222%22%2F%3E%3Cpath%20d%3D%22M40%2073%20q-10%20-8%200%20-16%20q10%20-8%200%20-16%20q-10%20-8%200%20-16%22%20stroke%3D%22%23DC6046%22%20stroke-width%3D%222%22%20fill%3D%22none%22%2F%3E%3Cpath%20d%3D%22M36%2032%20L40%2024%20L44%2032%22%20stroke%3D%22%23DC6046%22%20fill%3D%22none%22%20stroke-width%3D%222%22%2F%3E%3Cpath%20d%3D%22M80%2073%20q-10%20-8%200%20-16%20q10%20-8%200%20-16%20q-10%20-8%200%20-16%22%20stroke%3D%22%23DC6046%22%20stroke-width%3D%222%22%20fill%3D%22none%22%2F%3E%3Cpath%20d%3D%22M76%2032%20L80%2024%20L84%2032%22%20stroke%3D%22%23DC6046%22%20fill%3D%22none%22%20stroke-width%3D%222%22%2F%3E%3Cpath%20d%3D%22M120%2073%20q-10%20-8%200%20-16%20q10%20-8%200%20-16%20q-10%20-8%200%20-16%22%20stroke%3D%22%23DC6046%22%20stroke-width%3D%222%22%20fill%3D%22none%22%2F%3E%3Cpath%20d%3D%22M116%2032%20L120%2024%20L124%2032%22%20stroke%3D%22%23DC6046%22%20fill%3D%22none%22%20stroke-width%3D%222%22%2F%3E%3Ctext%20x%3D%2280%22%20y%3D%2215%22%20text-anchor%3D%22middle%22%20font-size%3D%2211%22%20fill%3D%22currentColor%22%3ECooler%20air%3C%2Ftext%3E%3Ctext%20x%3D%2280%22%20y%3D%22102%22%20text-anchor%3D%22middle%22%20font-size%3D%2211%22%20fill%3D%22currentColor%22%3EWarmer%20water%3C%2Ftext%3E%3C%2Fsvg%3E)

**Latent heat transfer**

Water evaporates and carries energy into the air as water vapor.

Usually the dominant mechanism.

**Sensible heat transfer**

When the water is warmer than the air, heat transfers directly from the water to the air without a phase change.

Secondary under typical design conditions.

Mathematically:

$$\boxed{\dot Q_{\text{total}}=\dot Q_{\text{latent}}+\dot Q_{\text{sensible}}}$$

The relative contributions depend on the outdoor air conditions and the operating conditions of the tower.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://handbook.ashrae.org\&sz=32)

ASHRAE Handbook Online+1



# **5. How much heat does a cooling tower reject?**

From the water side, it is exactly the same fundamental equation you already use for chillers and heat exchangers.

$$\boxed{\dot Q=\dot m c_p\Delta T}$$

Where:

| Variable       | Meaning                          | Unit     |
| -------------- | -------------------------------- | -------- |
| $\dot Q$   | Heat rejection rate              | kW       |
| $\dot m$   | Circulating water mass flow rate | kg/s     |
| $c_p$      | Specific heat of water           | kJ/kg·°C |
| $\Delta T$ | Water temperature reduction      | °C       |

This is the standard practical approximation, neglecting the small change in circulating water mass through the tower.

Suppose we have the following cooling tower:

- Water flow rate: 100 kg/s
- Entering water temperature: 35°C (95°F)
- Leaving water temperature: 30°C (86°F)

$$\dot Q=100\times4.18\times(35-30)$$

$$\boxed{\dot Q=2,090\text{ kW}=2.09\text{ MW}}$$

We are rejecting over 2 MW of thermal energy into the atmosphere.

## **How much water actually evaporates?**

For illustration, assume 80% of the heat is rejected through evaporation and 20% through sensible heat transfer.

![[Pasted image 20261126185359.png]]


For evaporation:

$$\dot Q_{\text{latent}}=\dot m_{\text{evap}}h_{fg}$$

Rearranging:

$$\dot m_{\text{evap}}=\frac{1,672}{2,430}$$

$$\boxed{\dot m_{\text{evap}}\approx0.69\text{ kg/s}}$$

### **Where the entering water goes**

![651](data:image/svg+xml;charset=utf-8,%3Csvg%20font-family%3D%22-apple-system-body%2C%20ui-sans-serif%2C%20-apple-system%2C%20system-ui%2C%20%26quot%3BSegoe%20UI%26quot%3B%2C%20Helvetica%2C%20%26quot%3BApple%20Color%20Emoji%26quot%3B%2C%20Arial%2C%20sans-serif%2C%20%26quot%3BSegoe%20UI%20Emoji%26quot%3B%2C%20%26quot%3BSegoe%20UI%20Symbol%26quot%3B%22%20font-weight%3D%22400%22%20data-d-component%3D%22svg%22%20fill%3D%22currentColor%22%20style%3D%22color%3Argb\(13%2C%2013%2C%2013\)%22%20viewBox%3D%220%200%20320%20155%22%20width%3D%22100%25%22%20xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%3E%3Crect%20x%3D%228%22%20y%3D%228%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2223.5%22%20y%3D%228%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2239%22%20y%3D%228%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2254.5%22%20y%3D%228%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2270%22%20y%3D%228%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2285.5%22%20y%3D%228%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22101%22%20y%3D%228%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22116.5%22%20y%3D%228%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22132%22%20y%3D%228%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22147.5%22%20y%3D%228%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22163%22%20y%3D%228%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22178.5%22%20y%3D%228%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22194%22%20y%3D%228%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22209.5%22%20y%3D%228%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22225%22%20y%3D%228%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22240.5%22%20y%3D%228%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22256%22%20y%3D%228%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22271.5%22%20y%3D%228%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22287%22%20y%3D%228%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22302.5%22%20y%3D%228%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%228%22%20y%3D%2227%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2223.5%22%20y%3D%2227%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2239%22%20y%3D%2227%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2254.5%22%20y%3D%2227%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2270%22%20y%3D%2227%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2285.5%22%20y%3D%2227%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22101%22%20y%3D%2227%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22116.5%22%20y%3D%2227%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22132%22%20y%3D%2227%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22147.5%22%20y%3D%2227%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22163%22%20y%3D%2227%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22178.5%22%20y%3D%2227%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22194%22%20y%3D%2227%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22209.5%22%20y%3D%2227%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22225%22%20y%3D%2227%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22240.5%22%20y%3D%2227%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22256%22%20y%3D%2227%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22271.5%22%20y%3D%2227%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22287%22%20y%3D%2227%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22302.5%22%20y%3D%2227%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%228%22%20y%3D%2246%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2223.5%22%20y%3D%2246%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2239%22%20y%3D%2246%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2254.5%22%20y%3D%2246%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2270%22%20y%3D%2246%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2285.5%22%20y%3D%2246%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22101%22%20y%3D%2246%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22116.5%22%20y%3D%2246%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22132%22%20y%3D%2246%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22147.5%22%20y%3D%2246%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22163%22%20y%3D%2246%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22178.5%22%20y%3D%2246%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22194%22%20y%3D%2246%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22209.5%22%20y%3D%2246%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22225%22%20y%3D%2246%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22240.5%22%20y%3D%2246%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22256%22%20y%3D%2246%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22271.5%22%20y%3D%2246%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22287%22%20y%3D%2246%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22302.5%22%20y%3D%2246%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%228%22%20y%3D%2265%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2223.5%22%20y%3D%2265%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2239%22%20y%3D%2265%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2254.5%22%20y%3D%2265%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2270%22%20y%3D%2265%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2285.5%22%20y%3D%2265%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22101%22%20y%3D%2265%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22116.5%22%20y%3D%2265%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22132%22%20y%3D%2265%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22147.5%22%20y%3D%2265%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22163%22%20y%3D%2265%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22178.5%22%20y%3D%2265%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22194%22%20y%3D%2265%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22209.5%22%20y%3D%2265%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22225%22%20y%3D%2265%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22240.5%22%20y%3D%2265%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22256%22%20y%3D%2265%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22271.5%22%20y%3D%2265%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22287%22%20y%3D%2265%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22302.5%22%20y%3D%2265%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%228%22%20y%3D%2284%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2223.5%22%20y%3D%2284%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2239%22%20y%3D%2284%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2254.5%22%20y%3D%2284%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2270%22%20y%3D%2284%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%2285.5%22%20y%3D%2284%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22101%22%20y%3D%2284%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22116.5%22%20y%3D%2284%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22132%22%20y%3D%2284%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22147.5%22%20y%3D%2284%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22163%22%20y%3D%2284%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22178.5%22%20y%3D%2284%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22194%22%20y%3D%2284%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22209.5%22%20y%3D%2284%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22225%22%20y%3D%2284%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22240.5%22%20y%3D%2284%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22256%22%20y%3D%2284%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22271.5%22%20y%3D%2284%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22287%22%20y%3D%2284%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%233788cd%22%20opacity%3D%220.8%22%2F%3E%3Crect%20x%3D%22302.5%22%20y%3D%2284%22%20width%3D%2211.5%22%20height%3D%2215%22%20rx%3D%223%22%20fill%3D%22%23e08a46%22%20opacity%3D%220.9%22%2F%3E%3Crect%20x%3D%228%22%20y%3D%22112%22%20width%3D%2210%22%20height%3D%2210%22%20rx%3D%222%22%20fill%3D%22%233788cd%22%2F%3E%3Ctext%20x%3D%2225%22%20y%3D%22121%22%20font-size%3D%2212%22%20fill%3D%22currentColor%22%3E~99.3%25%20remains%20liquid%3C%2Ftext%3E%3Crect%20x%3D%228%22%20y%3D%22135%22%20width%3D%2210%22%20height%3D%2210%22%20rx%3D%222%22%20fill%3D%22%23e08a46%22%2F%3E%3Ctext%20x%3D%2225%22%20y%3D%22144%22%20font-size%3D%2212%22%20fill%3D%22currentColor%22%3E~0.7%25%20evaporates%3C%2Ftext%3E%3C%2Fsvg%3E)

| Water entering | Liquid water remaining |
| -------------- | ---------------------- |
| **100 kg/s**   | **99.31 kg/s**         |

We evaporated less than 1% of the incoming water and managed to cool the remaining water by 5°C.

The 80/20 heat transfer split is an illustrative assumption, not a fixed cooling tower characteristic.

# **6. What determines how cold the water can get?**

Here comes arguably the most important engineering concept for cooling tower performance:

**Wet-bulb temperature.**

There are two outdoor air temperatures you need to distinguish.

![](data:image/svg+xml;charset=utf-8,%3Csvg%20font-family%3D%22-apple-system-body%2C%20ui-sans-serif%2C%20-apple-system%2C%20system-ui%2C%20%26quot%3BSegoe%20UI%26quot%3B%2C%20Helvetica%2C%20%26quot%3BApple%20Color%20Emoji%26quot%3B%2C%20Arial%2C%20sans-serif%2C%20%26quot%3BSegoe%20UI%20Emoji%26quot%3B%2C%20%26quot%3BSegoe%20UI%20Symbol%26quot%3B%22%20font-weight%3D%22400%22%20data-d-component%3D%22svg%22%20fill%3D%22currentColor%22%20style%3D%22color%3Argb\(13%2C%2013%2C%2013\)%22%20viewBox%3D%220%200%20150%20150%22%20width%3D%22100%25%22%20xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%3E%3Crect%20x%3D%2259%22%20y%3D%2210%22%20width%3D%2224%22%20height%3D%22105%22%20rx%3D%2212%22%20stroke%3D%22%2389939e%22%20stroke-width%3D%222%22%20fill%3D%22%2389939e%22%20fill-opacity%3D%22.08%22%2F%3E%3Ccircle%20cx%3D%2271%22%20cy%3D%22119%22%20r%3D%2219%22%20fill%3D%22%23DC6046%22%2F%3E%3Crect%20x%3D%2265%22%20y%3D%2229%22%20width%3D%2212%22%20height%3D%2292%22%20rx%3D%226%22%20fill%3D%22%23DC6046%22%2F%3E%3Cpath%20d%3D%22M86%2025%20H94%22%20stroke%3D%22currentColor%22%20stroke-opacity%3D%22.5%22%2F%3E%3Cpath%20d%3D%22M86%2043%20H94%22%20stroke%3D%22currentColor%22%20stroke-opacity%3D%22.5%22%2F%3E%3Cpath%20d%3D%22M86%2061%20H94%22%20stroke%3D%22currentColor%22%20stroke-opacity%3D%22.5%22%2F%3E%3Cpath%20d%3D%22M86%2079%20H94%22%20stroke%3D%22currentColor%22%20stroke-opacity%3D%22.5%22%2F%3E%3Cpath%20d%3D%22M86%2097%20H94%22%20stroke%3D%22currentColor%22%20stroke-opacity%3D%22.5%22%2F%3E%3Ctext%20x%3D%22100%22%20y%3D%2233%22%20font-size%3D%2211%22%20fill%3D%22%23DC6046%22%3E35%C2%B0C%3C%2Ftext%3E%3C%2Fsvg%3E)![](data:image/svg+xml;charset=utf-8,%3Csvg%20font-family%3D%22-apple-system-body%2C%20ui-sans-serif%2C%20-apple-system%2C%20system-ui%2C%20%26quot%3BSegoe%20UI%26quot%3B%2C%20Helvetica%2C%20%26quot%3BApple%20Color%20Emoji%26quot%3B%2C%20Arial%2C%20sans-serif%2C%20%26quot%3BSegoe%20UI%20Emoji%26quot%3B%2C%20%26quot%3BSegoe%20UI%20Symbol%26quot%3B%22%20font-weight%3D%22400%22%20data-d-component%3D%22svg%22%20fill%3D%22currentColor%22%20style%3D%22color%3Argb\(13%2C%2013%2C%2013\)%22%20viewBox%3D%220%200%20150%20150%22%20width%3D%22100%25%22%20xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%3E%3Crect%20x%3D%2259%22%20y%3D%2210%22%20width%3D%2224%22%20height%3D%22105%22%20rx%3D%2212%22%20stroke%3D%22%2389939e%22%20stroke-width%3D%222%22%20fill%3D%22%2389939e%22%20fill-opacity%3D%22.08%22%2F%3E%3Ccircle%20cx%3D%2271%22%20cy%3D%22119%22%20r%3D%2219%22%20fill%3D%22%233284CE%22%2F%3E%3Crect%20x%3D%2265%22%20y%3D%2261%22%20width%3D%2212%22%20height%3D%2260%22%20rx%3D%226%22%20fill%3D%22%233284CE%22%2F%3E%3Crect%20x%3D%2246%22%20y%3D%22100%22%20width%3D%2250%22%20height%3D%2242%22%20rx%3D%2210%22%20fill%3D%22%2370aee0%22%20fill-opacity%3D%22.35%22%20stroke%3D%22%233284CE%22%20stroke-dasharray%3D%223%203%22%2F%3E%3Cpath%20d%3D%22M86%2025%20H94%22%20stroke%3D%22currentColor%22%20stroke-opacity%3D%22.5%22%2F%3E%3Cpath%20d%3D%22M86%2043%20H94%22%20stroke%3D%22currentColor%22%20stroke-opacity%3D%22.5%22%2F%3E%3Cpath%20d%3D%22M86%2061%20H94%22%20stroke%3D%22currentColor%22%20stroke-opacity%3D%22.5%22%2F%3E%3Cpath%20d%3D%22M86%2079%20H94%22%20stroke%3D%22currentColor%22%20stroke-opacity%3D%22.5%22%2F%3E%3Cpath%20d%3D%22M86%2097%20H94%22%20stroke%3D%22currentColor%22%20stroke-opacity%3D%22.5%22%2F%3E%3Ctext%20x%3D%22100%22%20y%3D%2266%22%20font-size%3D%2211%22%20fill%3D%22%233284CE%22%3E25%C2%B0C%3C%2Ftext%3E%3Cpath%20d%3D%22M8%20105%20H39%20M33%20101%20L39%20105%20L33%20109%22%20stroke%3D%22%233284CE%22%20fill%3D%22none%22%20stroke-width%3D%221.5%22%2F%3E%3Cpath%20d%3D%22M8%20120%20H39%20M33%20116%20L39%20120%20L33%20124%22%20stroke%3D%22%233284CE%22%20fill%3D%22none%22%20stroke-width%3D%221.5%22%2F%3E%3Cpath%20d%3D%22M8%20135%20H39%20M33%20131%20L39%20135%20L33%20139%22%20stroke%3D%22%233284CE%22%20fill%3D%22none%22%20stroke-width%3D%221.5%22%2F%3E%3Ctext%20x%3D%2227%22%20y%3D%2295%22%20font-size%3D%229%22%20text-anchor%3D%22middle%22%20fill%3D%22currentColor%22%3EAir%3C%2Ftext%3E%3C%2Fsvg%3E)

**Dry-bulb temperature (DB)**

The normal air temperature reported by a weather station.

**Wet-bulb temperature (WB)**

The temperature measured by a ventilated thermometer covered with a wet cloth and cooled by evaporation.

If the air is dry, more evaporation can occur from the wet cloth, and the thermometer becomes colder.

If the air is already very humid, less evaporation can occur, and the thermometer remains warmer.

If the air is fully saturated (100% relative humidity), the two temperatures are equal.

## **Why this matters so much**

A conventional dry cooler is fundamentally limited by the outdoor dry-bulb temperature.

An evaporative cooling tower is fundamentally limited by the entering outdoor wet-bulb temperature.

This means a cooling tower can produce water that is **colder than the outdoor air itself.**

[image](https://www.google.com/s2/favicons?domain=https://handbook.ashrae.org\&sz=32)

ASHRAE Handbook Online+1

### **Explore the effect of outdoor humidity**

Outdoor air temperature

## **35°C**

15°C

30°C

45°C

Relative humidity

## **45%**

Dry air

Saturated air

Dry-bulb temperature

**35.0°C**

Wet-bulb temperature

**25.6°C**

Theoretical water cooling limit

# **25.6°C**

Leaving water with assumed 4°C approach

# **29.6°C**

Approximate wet-bulb calculation at standard atmospheric pressure. The fixed 4°C approach is assumed for illustration, not a prediction of actual tower performance.

Play with the humidity slider while keeping the outdoor temperature constant. Notice how significantly the theoretical cooling limit changes.

This is why humidity matters so much for evaporative cooling systems.

# **7. Cooling tower range and approach**

These are two terms you will encounter in virtually every cooling tower specification.

Suppose we have the following conditions:

![670](data:image/svg+xml;charset=utf-8,%3Csvg%20font-family%3D%22-apple-system-body%2C%20ui-sans-serif%2C%20-apple-system%2C%20system-ui%2C%20%26quot%3BSegoe%20UI%26quot%3B%2C%20Helvetica%2C%20%26quot%3BApple%20Color%20Emoji%26quot%3B%2C%20Arial%2C%20sans-serif%2C%20%26quot%3BSegoe%20UI%20Emoji%26quot%3B%2C%20%26quot%3BSegoe%20UI%20Symbol%26quot%3B%22%20font-weight%3D%22400%22%20data-d-component%3D%22svg%22%20fill%3D%22currentColor%22%20style%3D%22color%3Argb\(237%2C%20237%2C%20237\)%22%20viewBox%3D%220%200%20330%20250%22%20width%3D%22100%25%22%20xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%3E%3Cdefs%3E%3ClinearGradient%20id%3D%22tempgrad%22%20x1%3D%220%22%20y1%3D%220%22%20x2%3D%220%22%20y2%3D%221%22%3E%3Cstop%20offset%3D%220%25%22%20stop-color%3D%22%23DC6046%22%2F%3E%3Cstop%20offset%3D%22100%25%22%20stop-color%3D%22%233284CE%22%2F%3E%3C%2FlinearGradient%3E%3C%2Fdefs%3E%3Crect%20x%3D%2234%22%20y%3D%2225%22%20width%3D%2212%22%20height%3D%22190%22%20rx%3D%226%22%20fill%3D%22url\(%23tempgrad\)%22%2F%3E%3Ccircle%20cx%3D%2240%22%20cy%3D%2240%22%20r%3D%227%22%20fill%3D%22%23DC6046%22%20stroke%3D%22%23fff%22%20stroke-width%3D%221.5%22%2F%3E%3Cpath%20d%3D%22M52%2040%20H216%22%20stroke%3D%22%23DC6046%22%20stroke-opacity%3D%22.5%22%20stroke-dasharray%3D%224%203%22%2F%3E%3Ctext%20x%3D%2261%22%20y%3D%2230%22%20font-size%3D%2218%22%20font-weight%3D%22600%22%20fill%3D%22%23DC6046%22%3E35%C2%B0C%3C%2Ftext%3E%3Ctext%20x%3D%2261%22%20y%3D%2258%22%20font-size%3D%2212%22%20fill%3D%22currentColor%22%3EEntering%20water%3C%2Ftext%3E%3Ccircle%20cx%3D%2240%22%20cy%3D%22125%22%20r%3D%227%22%20fill%3D%22%233284CE%22%20stroke%3D%22%23fff%22%20stroke-width%3D%221.5%22%2F%3E%3Cpath%20d%3D%22M52%20125%20H216%22%20stroke%3D%22%233284CE%22%20stroke-opacity%3D%22.5%22%20stroke-dasharray%3D%224%203%22%2F%3E%3Ctext%20x%3D%2261%22%20y%3D%22115%22%20font-size%3D%2218%22%20font-weight%3D%22600%22%20fill%3D%22%233284CE%22%3E30%C2%B0C%3C%2Ftext%3E%3Ctext%20x%3D%2261%22%20y%3D%22143%22%20font-size%3D%2212%22%20fill%3D%22currentColor%22%3ELeaving%20water%3C%2Ftext%3E%3Ccircle%20cx%3D%2240%22%20cy%3D%22210%22%20r%3D%227%22%20fill%3D%22%233284CE%22%20stroke%3D%22%23fff%22%20stroke-width%3D%221.5%22%2F%3E%3Cpath%20d%3D%22M52%20210%20H216%22%20stroke%3D%22%233284CE%22%20stroke-opacity%3D%22.5%22%20stroke-dasharray%3D%224%203%22%2F%3E%3Ctext%20x%3D%2261%22%20y%3D%22200%22%20font-size%3D%2218%22%20font-weight%3D%22600%22%20fill%3D%22%233284CE%22%3E25%C2%B0C%3C%2Ftext%3E%3Ctext%20x%3D%2261%22%20y%3D%22228%22%20font-size%3D%2212%22%20fill%3D%22currentColor%22%3EOutdoor%20wet-bulb%3C%2Ftext%3E%3Cpath%20d%3D%22M223%2040%20H232%20V125%20H223%22%20stroke%3D%22%23DC6046%22%20stroke-width%3D%221.5%22%20fill%3D%22none%22%2F%3E%3Ctext%20x%3D%22241%22%20y%3D%2277%22%20font-size%3D%2212%22%20fill%3D%22currentColor%22%3ERange%3C%2Ftext%3E%3Ctext%20x%3D%22241%22%20y%3D%2296%22%20font-size%3D%2219%22%20font-weight%3D%22600%22%20fill%3D%22%23DC6046%22%3E5%C2%B0C%3C%2Ftext%3E%3Cpath%20d%3D%22M223%20125%20H232%20V210%20H223%22%20stroke%3D%22%233284CE%22%20stroke-width%3D%221.5%22%20fill%3D%22none%22%2F%3E%3Ctext%20x%3D%22241%22%20y%3D%22162%22%20font-size%3D%2212%22%20fill%3D%22currentColor%22%3EApproach%3C%2Ftext%3E%3Ctext%20x%3D%22241%22%20y%3D%22181%22%20font-size%3D%2219%22%20font-weight%3D%22600%22%20fill%3D%22%233284CE%22%3E5%C2%B0C%3C%2Ftext%3E%3Ctext%20x%3D%22165%22%20y%3D%22243%22%20font-size%3D%2210%22%20fill%3D%22currentColor%22%20text-anchor%3D%22middle%22%3ETheoretical%20limit%20at%20the%20entering%20wet-bulb%20temperature%3C%2Ftext%3E%3C%2Fsvg%3E)

## **Range**

Range tells you how much the water temperature decreases as it passes through the tower.

$$\text{Range}=T_{\text{hot water}}-T_{\text{cold water}}$$
$$35-30=\boxed{5^\circ C}$$

Range is directly connected to heat rejection and water flow rate:

$$\text{Range}=\frac{\dot Q}{\dot m c_p}$$

## **Approach**

Approach tells you how close the cooling tower gets to its theoretical minimum temperature.
$$\text{Approach}=T_{\text{cold water}}-T_{\text{wet bulb}}$$
$$30-25=\boxed{5^\circ C}$$

A smaller approach generally requires more heat transfer capability, such as a larger tower, more fill or greater airflow, for the same heat load and water flow.

==The closer you try to get to the wet-bulb temperature, the more difficult cooling becomes.==

# **8. What affects the amount of heat the tower can reject?**

There are six main factors.

| Factor                             | Effect on cooling capability                                                       |
| ---------------------------------- | ---------------------------------------------------------------------------------- |
| Outdoor wet-bulb temperature       | Lower WB allows colder water production.                                           |
| Airflow rate                       | More fresh air generally increases heat and moisture removal.                      |
| Water temperature                  | Warmer entering water generally increases the driving potential for heat transfer. |
| Water flow rate                    | Changes the cooling range and the water-to-air flow ratio.                         |
| Fill surface area                  | More effective contact area improves heat and mass transfer.                       |
| Water distribution and cleanliness | Poor distribution, scaling and fouling reduce performance.                         |

## **Why are the fans so important?**

Imagine two identical containers of hot water.

**Without airflow**

Air near the water becomes increasingly humid. Evaporation slows down.

**With airflow**

Moist air is continuously replaced with fresh air, allowing evaporation to continue at a higher rate.

So the fan's main purpose is not simply to blow steam away. It is to continuously supply air that can absorb more heat and moisture.

From the air side, the heat rejection can approximately be expressed as:

$$\boxed{\dot Q=\dot m_{\text{air}}(h_{\text{out}}-h_{\text{in}})}$$

Here, $h$ represents moist-air enthalpy, which accounts for both the thermal energy and the energy associated with water vapor.

More airflow generally increases the tower's heat rejection capability, although the relationship is not perfectly linear.

## **One important engineering distinction**

A cooling tower doesn't independently decide how much heat to reject.

If the connected system supplies 2 MW of heat continuously, the tower must reject approximately 2 MW in steady-state operation.

What the tower's performance determines is **the water temperature at which it can successfully reject that heat.**

If outdoor humidity increases or fan speed decreases, the circulating water temperatures may rise until a new thermal equilibrium is reached.

# **9. Interactive cooling tower calculation**

You can use this simple calculator to develop an intuition for how water flow, cooling range and evaporation are related.

### **Cooling tower heat and water balance**

Circulating water flow rate

**100 kg/s**

Entering water temperature

35°C

Leaving water temperature

30°C

Heat rejected by evaporation (assumed)

**80%**

Total thermal heat rejection

# **2.090 MW**

Latent: 1672 kWSensible: 418 kW

Cooling range

# **5°C**

Evaporation rate

# **0.69 kg/s**

Water evaporated

# **2.48 m³/h**

Fraction evaporated

# **0.69%**

Daily evaporative water loss

# **59.4 m³/day**

Remaining liquid flow

# **99.31 kg/s**

Reset exampleThis calculates the required heat rejection and estimated evaporation for specified water temperatures. It does not determine whether a particular tower can achieve those temperatures under actual outdoor conditions.

# **10. What happens to the water that is lost?**

Because a portion of the water evaporates every time it circulates, we need to continuously replenish the system.

There are three main water losses:

- **Evaporation:** liquid water becomes vapor and leaves with the air.
- **Drift:** small liquid droplets escape with the exhaust air.
- **Blowdown:** some water is intentionally discharged because evaporation leaves dissolved minerals behind, gradually increasing their concentration.

The water balance is therefore:

$$\boxed{\text{Makeup}=\text{Evaporation}+\text{Drift}+\text{Blowdown}}$$

This is why cooling towers in large data centers have significant water consumption in addition to their electrical consumption.

# **11. Is the white cloud coming out of a cooling tower steam?**

[Das waren Deutschlands Kernkraftwerke](https://images.openai.com/static-rsc-4/ssbOfa0VvfrF1NxSB-S91DOK4E3VVNLPMLAYMFoH8v2tjQeQ-KutI5a9_WVREvax_HMhZSbYVjRZFJBbApL_haPpDkFYPN82Ne2BOD7GSQs1bCTcaI8UfyCZ4lJHUT5tq2FNxSrnqwSa_uS0rOGH64gsnRI8ncxbCdVZykwk6NA?purpose=inline)

[From Idle to Ideal: How to Safely Start Your Cooling Tower](https://images.openai.com/static-rsc-4/n2Dwpz2NDYMrVJTQrXZqwE7mIrMUMIlmmSM04nAWmF3lcamx-XYBCbvp1Ti5QRWh2bDC1RRJJeWcBBN-5p3LHbVGdN2v77qtC4w-UD1tZxVSsAW4HQP1IO8Zo1iNIH_GgNuYKtHdT-ac2XGsieclf3mxvksE-7InLdHzH3VM46Y?purpose=inline)

[News | Brook Byers Institute for Sustainable Systems](https://images.openai.com/static-rsc-4/u_YdHikBiKXnk8-bZB2mHkTtgQ4qx1NBaeE6BbQLBDSVYMRPy-OaGeA01wWf6eFVNW7c8v95sYXzR0p5SlzAfCGett3waPZCLDUzaUw4r_lJmb7Rqpi9KwLqJp8yWrW9vthnG5mVIfZ5L1gWoo4J8bh-elRBYXVdkvxLB3Vfjpg?purpose=inline)

11

Technically, water vapor is invisible.

The white cloud that you sometimes see is mostly tiny liquid water droplets formed when the warm, humid exhaust air mixes with cooler outdoor air and some of the vapor condenses.

It is similar to the visible cloud you produce when breathing outside on a cold winter day.

The tower is not a boiler, and the fan is not circulating steam in a closed loop. It is exhausting moist air into the atmosphere. Large natural-draft power plant cooling towers can even accomplish this airflow without mechanical fans.

# **12. Connecting everything back to the data center**

**Data center IT equipment**

Electrical energy becomes heat

Heat

**Chilled water / facility water loop**

Water absorbs equipment heat

**Chiller or waterside economizer**

Transfers heat to the tower water loop

**Cooling tower**

Transfers heat from water to air

**Atmosphere**

Heat leaves the system

**Cooled water**

Returns to the loop

For a chiller-based system, remember that the cooling tower must reject both the heat absorbed from the data center and the energy added by the compressor.

$$\dot Q_{\text{tower}}=\dot Q_{\text{cooling}}+\dot W_{\text{compressor}}$$

For example, neglecting other auxiliary heat gains:

| Energy                             | Amount    |
| ---------------------------------- | --------- |
| Data center cooling load           | 10 MW     |
| Chiller compressor power           | 2 MW      |
| Total cooling tower heat rejection | **12 MW** |

In waterside economizer operation, you can bypass the compressor when outdoor conditions are favorable, reducing the energy consumption and the associated heat rejection load.

## **The fundamental concepts to remember**

If you remember just five equations from this discussion, make them these:

| Concept                               | Equation                                                   |
| ------------------------------------- | ---------------------------------------------------------- |
| Total heat rejection                  | $\dot Q=\dot m c_p\Delta T$                            |
| Evaporative heat rejection            | $\dot Q_{\text{latent}}=\dot m_{\text{evap}}h_{fg}$ |
| Cooling range                         | $T_{\text{hot}}-T_{\text{cold}}$                     |
| Cooling approach                      | $T_{\text{cold}}-T_{\text{WB}}$                      |
| Minimum theoretical water temperature | $T_{\text{WB}}$                                       |

**The simplest mental model:** A cooling tower spreads warm water over a very large surface area, brings it into contact with continuously moving outdoor air, sacrifices a small fraction of that water through evaporation, and returns the remaining water at a lower temperature.

The water transports heat. The fill facilitates heat transfer. The evaporation absorbs energy. The fan transports heat and moisture away. The atmosphere is the ultimate heat sink.

For further engineering reference, the [ASHRAE Handbook — Chapter 40: Cooling Towers](https://handbook.ashrae.org/handbooks/S24/SI/S24_Ch40/S24_Ch40_si.aspx?utm_source=chatgpt.com) covers these same fundamentals in greater technical depth.