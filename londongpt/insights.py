"""Deterministic plain-English insights, always derived from displayed evidence."""
from math import isfinite
from statistics import mean

def numeric_rows(rows,key):
    return [r for r in rows if isinstance(r.get(key),(int,float)) and isfinite(r[key])]

def insights(r):
    if r.get('error'):return []
    rows=r.get('rows',[]);category=r['category'];spec=r.get('chart')
    if category=='transport':
        affected=[x['line'] for x in rows if x.get('status') and x['status'].casefold()!='good service']
        return [f'{len(affected)} of {len(rows)} returned lines have a status other than Good Service.', 'Affected lines: '+', '.join(affected)] if affected else ['No non-good-service status is shown in the returned rows.'] if rows else []
    if category=='weather':
        wet=numeric_rows(rows,'Rain probability %');temp=numeric_rows(rows,'Temperature °C')
        return ([f"Temperature range: {min(x['Temperature °C'] for x in temp):.1f}–{max(x['Temperature °C'] for x in temp):.1f} °C."] if temp else [])+([f"Highest hourly rain probability: {max(x['Rain probability %'] for x in wet):.0f}%."] if wet else [])
    if category=='cycling':
        avail=numeric_rows(rows,'bikes');return [f"{sum(x['bikes'] for x in avail)} bikes across {len(avail)} displayed docks with reported bike counts."] if avail else []
    if category=='knowledge' or not spec:return []
    x,y=spec['x'],spec['y'];data=numeric_rows(rows,y)
    if not data:return []
    high=max(data,key=lambda row:row[y]);low=min(data,key=lambda row:row[y]);fmt=lambda v:f'£{v:,.0f}' if category=='housing' and y=='median' else f'{v:,.2f}'.rstrip('0').rstrip('.') if not isinstance(v,int) else f'{v:,}'
    if category=='housing':
        if len(data)==1:return [f"{high[x]}: median registered price {fmt(high[y])}."]
        return [f"Highest median among returned groups: {high[x]} — {fmt(high[y])}.",f"Lowest median among returned groups: {low[x]} — {fmt(low[y])}. Difference: {fmt(high[y]-low[y])}."]
    if category=='air':return [f"Forecast range: {fmt(low[y])}–{fmt(high[y])} µg/m³.",f"Mean across displayed forecast hours: {mean(t[y] for t in data):.1f} µg/m³."]
    if category in ('crime','food','business'):return [f"Largest category among returned records: {high[x]} ({fmt(high[y])})."]
    if category=='population':return [f"Largest displayed borough-year total: {high[x]}, {high['year']}: {fmt(high[y])} residents."]
    if category=='fire':return [] # avoid operational comparisons or rankings
    if category=='energy':return [f"Largest reported generation mix share: {high[x]} ({fmt(high[y])}%)."]
    return []
