"""Hourly real inputs for cooling_sim.py --real: New York City, Mon-Fri 2024-05-13..17 (local time).
  weather : Open-Meteo archive (T_db, T_wb), fetched in UTC and converted to local time.
  price   : NYISO day-ahead LBMP, zone N.Y.C. (wholesale) + PRICE_ADDER (delivery + retail; assumed).
  GPU inf.: Azure LLM inference trace 2024, conversation service (week of 2024-05-12..18 UTC): tokens/h.
  CPU web : Bitbrains GWA-T-12 fastStorage (1,250 VMs, 2013): sum CPU usage / sum provisioned, hourly,
            Amsterdam local time; the Mon-Fri week 2013-08-19..23 is aligned to the sim days by weekday and hour.
Workload columns are raw (shape only); cooling_sim.py rescales them to its own load ranges.
Run: python get_2024_inputs.py  -> historical_inputs_2024.csv (120 rows). Azure CSV (1.1 GB) is cached in raw/.
"""
import io, zipfile
from pathlib import Path
import pandas as pd, requests

HERE = Path(__file__).parent
DAYS, TZ = pd.date_range("2024-05-13", periods=5, freq="D"), "America/New_York"
BB_DAYS = pd.date_range("2013-08-19", periods=5, freq="D")       # Bitbrains Mon-Fri, matches DAYS by weekday
PRICE_ADDER = .06                                                 # $/kWh delivery + retail on top of wholesale
idx = pd.date_range(DAYS[0], periods=24 * len(DAYS), freq="h", tz=TZ)
assert (DAYS.day_of_week == BB_DAYS.day_of_week).all()

# 1. Weather (UTC -> local)
w = requests.get("https://archive-api.open-meteo.com/v1/archive", timeout=60, params=dict(
    latitude=40.7128, longitude=-74.0060, start_date=str(DAYS[0].date() - pd.Timedelta("1D")),
    end_date=str(DAYS[-1].date() + pd.Timedelta("1D")), timezone="GMT",
    hourly="temperature_2m,wet_bulb_temperature_2m")).json()["hourly"]
w = pd.DataFrame(w).set_index("time"); w.index = pd.to_datetime(w.index).tz_localize("UTC").tz_convert(TZ)

# 2. NYISO day-ahead zonal LBMP, N.Y.C. ($/MWh, hour-beginning local time)
r = requests.get("https://mis.nyiso.com/public/csv/damlbmp/20240501damlbmp_zone_csv.zip", timeout=120)
with zipfile.ZipFile(io.BytesIO(r.content)) as z:
    p = pd.concat(pd.read_csv(z.open(n)) for n in z.namelist() if n.endswith(".csv"))
p = p[p.Name.str.strip() == "N.Y.C."]
lbmp = p.set_index(pd.to_datetime(p["Time Stamp"]).dt.tz_localize(TZ))["LBMP ($/MWHr)"] / 1e3

# 3. Azure LLM conversation trace -> tokens per hour (prompt + generated)
az = HERE / "raw" / "AzureLLMInferenceTrace_conv_1week.csv"
if not az.exists():
    az.parent.mkdir(exist_ok=True)
    with requests.get("https://github.com/Azure/AzurePublicDataset/releases/download/dataset-llm-2024/"
                      "AzureLLMInferenceTrace_conv_1week.csv", stream=True, timeout=120) as s, open(az, "wb") as f:
        for b in s.iter_content(1 << 20): f.write(b)
tok = pd.Series(dtype=float, index=pd.DatetimeIndex([], tz=TZ))
for c in pd.read_csv(az, chunksize=1_000_000):
    h = pd.to_datetime(c.TIMESTAMP, utc=True, format="ISO8601").dt.tz_convert(TZ).dt.floor("h")
    tok = tok.add((c.ContextTokens + c.GeneratedTokens).groupby(h).sum(), fill_value=0)

# 4. Bitbrains CPU utilization (fleet aggregate), mapped onto the sim days by weekday + hour
use = cap = 0
with zipfile.ZipFile(HERE / "gwa_t_12_fastStorage.zip") as z:
    for n in (n for n in z.namelist() if n.endswith(".csv")):
        d = pd.read_csv(z.open(n), sep=";\t", engine="python", usecols=[0, 2, 3]); d.columns = ["t", "cap", "use"]
        g = d.groupby(pd.to_datetime(d.t, unit="s", utc=True).dt.floor("h"))[["cap", "use"]].mean()
        use, cap = g.use.add(use, fill_value=0), g.cap.add(cap, fill_value=0)
u = (use / cap).tz_convert("Europe/Amsterdam")
cpu = pd.concat(u[str(b.date())].set_axis(idx[24 * i:24 * i + 24]) for i, b in enumerate(BB_DAYS))

out = pd.DataFrame({"cpu_util_bitbrains": cpu, "gpu_tokens_per_h": tok.reindex(idx),
                    "T_db_C": w.temperature_2m.reindex(idx), "T_wb_C": w.wet_bulb_temperature_2m.reindex(idx),
                    "lbmp_USD_per_kWh": lbmp.reindex(idx), "price_USD_per_kWh": lbmp.reindex(idx) + PRICE_ADDER})
out.index.name = "time_local"
assert len(out) == 120 and not out.isna().any().any(), out[out.isna().any(axis=1)]
out.to_csv(HERE / "historical_inputs_2024.csv")
print(out.describe().round(3).to_string())
